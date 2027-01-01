// Drives `ci/assets/triage.js` on a page of stand-ins, with each answer from
// the server held until the step that gives it. `test_triage_page.py` runs it.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

class Element {
  constructor(tag) {
    Object.assign(this, { tag, kids: [], dataset: {}, at: {}, className: '', heard: {}, style: {}, value: '', maxLength: 2000, hidden: false, own: '' })
  }
  set textContent(text) { this.own = text; this.kids = [] }
  get textContent() { return this.own + this.kids.map(kid => kid.textContent ?? kid).join('') }
  append(...kids) { for (const kid of kids) { if (kid instanceof Element) kid.parentElement = this; this.kids.push(kid) } }
  replaceChildren(...kids) { this.own = ''; this.kids = []; this.append(...kids) }
  setAttribute(name, value) { this.at[name] = value }
  getAttribute(name) { return this.at[name] ?? null }
  removeAttribute(name) { delete this.at[name] }
  toggleAttribute(name, on) { if (on) this.at[name] = ''; else delete this.at[name] }
  addEventListener(event, then) { this.heard[event] = then }
  dispatchEvent() {}
  focus() { document.activeElement = this }
  scrollIntoView() {}
  get childElementCount() { return this.kids.length }
  get lastElementChild() { return this.kids.at(-1) }
  all() { return [this, ...this.kids.filter(kid => kid instanceof Element).flatMap(kid => kid.all())] }
  contains(one) { return this.all().includes(one) }
  querySelector(name) { return this.all().find(one => name === `[data-hold="${one.dataset.hold}"]`) }
  querySelectorAll() { return this.all().filter(one => one.dataset.say) }
  closest(name) { return (name.includes('data-triage') ? this.dataset.triage : this.dataset.say) ? this : null }
}

const parts = Object.fromEntries(['textarea', 'form button', '[data-left]', '[data-empty]', '[data-talk]', '[data-news]',
  'h3', '[data-where]', '[data-why]', 'ol', 'form', 'form [data-note]', '[data-back]'].map(name => [name, new Element(name)]))
const main = new Element('main')
const page = {}
globalThis.document = {
  activeElement: null,
  createElement: tag => new Element(tag),
  addEventListener: (event, then) => { page[event] = then },
  querySelector: name => {
    if (name.startsWith('main')) return main
    const inner = name.replace('[data-triage-pane] ', '')
    return inner[0] === '.' ? parts.ol.all().find(one => one.className === inner.slice(1)) : parts[inner]
  },
}
globalThis.CustomEvent = class {}
const kept = {}
globalThis.sessionStorage = { getItem: name => kept[name] ?? null, setItem: (name, value) => { kept[name] = value } }
globalThis.setInterval = () => 0
let timers = []
const real = setTimeout
globalThis.setTimeout = then => { timers.push(then); return then }
globalThis.clearTimeout = then => { timers = timers.filter(one => one !== then) }
let waiting = []
globalThis.fetch = (url, options) => new Promise((give, fail) => {
  waiting.push({ url, act: options?.body && JSON.parse(options.body).act, give, fail })
})

const settle = () => new Promise(then => real(then, 2))
const turn = (status, more) => ({ said: '', status, words: status, checks: false, checkers: [], reader: '', at: '', usual: '',
  answer: status === 'done' ? 'ans' : '', offers: status === 'asking' ? ['approve', 'hold'] : [], busy: status === 'acting', ...more })
const talk = (key, ...turns) => ({ key, title: key, id: key, why: '', where: turns.some(one => one.proposal) ? '' : 'w', turns,
  going: ['acting', 'asking'].includes(turns.at(-1)?.status) })
async function answer(which, body, status = 200) {
  const at = waiting.findIndex(one => one.act === which || one.url.endsWith(`of=${which}`))
  assert.ok(at >= 0, `nothing asked for ${which}`)
  waiting.splice(at, 1)[0].give({ ok: status < 400, status, json: async () => body })
  await settle()
}
const fine = { said: '' }
async function open(key) {
  const button = new Element('button')
  button.dataset.triage = key
  button.setAttribute('aria-label', `Triage: ${key}`)
  page.click({ target: button })
  await settle()
}
async function opened(key, ...turns) {
  await open(key)
  await answer('open', fine)
  await answer(key, talk(key, ...turns))
}
const box = parts.textarea
const type = text => { box.value = text; box.heard.input() }
const send = async () => { parts.form.heard.submit({ preventDefault() {} }); await settle() }
const fresh = () => { waiting = []; timers = []; for (const name of Object.keys(kept)) delete kept[name]; box.value = '' }
const button = act => parts.ol.all().find(one => one.dataset.say === act)

await import(`data:text/javascript,${encodeURIComponent(readFileSync(process.argv[2], 'utf8'))}`)

const steps = {
  async 'what is typed while a message is on its way is kept'() {
    await opened('A', turn('done'))
    type('first'); await send(); type('second')
    await answer('say', fine)
    await answer('A', talk('A', turn('done'), turn('acting', { said: 'first' })))
    assert.equal(box.value, 'second')
    assert.equal(kept['qm:draft A'], 'second')
  },
  async 'a message that was taken does not come back'() {
    await opened('A', turn('done'))
    type('hello'); await send()
    await open('B'); await open('A')
    assert.equal(box.value, '')
    await answer('say', fine)
    assert.equal(box.value, '')
    assert.equal(kept['qm:draft A'], '')
  },
  async 'a message that was refused comes back, and says why'() {
    await opened('A', turn('done'))
    type('hello'); await send()
    assert.equal(box.value, '')
    await answer('say', { said: 'too soon' }, 409)
    await answer('A', talk('A', turn('done')))
    assert.equal(box.value, 'hello')
    assert.equal(parts['[data-why]'].textContent, 'too soon')
  },
  async 'a talk being opened is not blanked by the last one'() {
    await opened('A', turn('acting'))
    await open('B')
    assert.equal(timers.length, 0)
    assert.match(parts.ol.textContent, /asking qmcp/)
    await answer('open', fine)
    await answer('B', { ...talk('B'), going: true })
    assert.match(parts.ol.textContent, /asking qmcp/)
    type('q')
    assert.equal(parts['form button'].getAttribute('aria-disabled'), 'true')
  },
  async 'an older answer never draws over a newer one'() {
    await opened('A', turn('acting'))
    timers[0](); await settle()
    const late = waiting.pop()
    await open('B')
    late.give({ ok: true, status: 200, json: async () => talk('A', turn('done', { answer: 'about A' })) })
    await settle()
    assert.doesNotMatch(parts.ol.textContent, /about A/)
    await answer('open', fine)
    await answer('B', talk('B', turn('done', { answer: 'about B' })))
    assert.match(parts.ol.textContent, /about B/)
  },
  async 'a word of progress leaves the rest of the talk alone'() {
    const before = turn('done')
    await opened('A', before, turn('acting', { said: 'more' }))
    const row = parts.ol.kids[1]
    timers[0](); await settle()
    await answer('A', talk('A', before, turn('acting', { said: 'more', words: 'read two', at: 'later' })))
    assert.equal(parts.ol.kids[1], row)
    assert.match(parts.ol.textContent, /read two/)
  },
  async 'the keyboard is not dropped when its button goes'() {
    await opened('A', turn('asking'))
    button('approve').focus()
    page.click({ target: button('approve') })
    assert.equal(button('hold').getAttribute('aria-disabled'), 'true')
    await settle()
    await answer('approve', fine)
    await answer('A', talk('A', turn('acting')))
    assert.equal(document.activeElement, parts.h3)
  },
  async 'a question from the harness comes before the next message'() {
    await opened('A', turn('asking', { reader: 'small:4b' }))
    type('wait'); await send()
    assert.equal(box.value, 'wait')
    assert.ok(!waiting.some(one => one.act === 'say'))
    assert.match(parts.ol.textContent, /small:4b/)
  },
  async 'an act a person may make is shown to press, and this page does not make it'() {
    const act = { act: 'archive', command: 'gh repo archive acme/kite', page: 'https://github.com/acme/kite/settings', suggested: true, holds: [] }
    await opened('A', turn('done', { answer: 'acme/kite is empty.', proposal: act }))
    const row = parts.ol.all().find(one => one.className === 'state proposal')
    assert.match(row.textContent, /your press\. This page does not do it\./)
    assert.match(row.textContent, /gh repo archive acme\/kite/)
    assert.equal(row.all().find(one => one.tag === 'a').href, act.page)
    assert.ok(!parts.ol.all().some(one => one.dataset.say), 'no button here sends the act')
    assert.match(parts['[data-where]'].textContent, /No model read anything/)
    await opened('B', turn('done', { proposal: { ...act, page: '', suggested: false, holds: ['2 open pull request(s)'] } }))
    const held = parts.ol.all().find(one => one.className === 'state proposal')
    assert.match(held.textContent, /Before you archive it: 2 open pull request/)
    assert.ok(!held.all().some(one => one.tag === 'a'))
  },
  async 'a note is kept at once, and asks nobody anything'() {
    const button = new Element('button')
    Object.assign(button.dataset, { triage: 'N', note: '' })
    button.setAttribute('aria-label', 'Note: N')
    page.click({ target: button })
    await settle()
    assert.ok(!waiting.some(one => one.act === 'open'), 'a note opens no question')
    await answer('N', talk('N'))
    assert.equal(box.disabled, false)
    type('decided on Tuesday: keep it')
    assert.equal(parts['form button'].getAttribute('aria-disabled'), 'true', 'nothing was asked, so nothing can follow it')
    assert.equal(parts['form [data-note]'].getAttribute('aria-disabled'), null)
    parts['form [data-note]'].heard.click(); await settle()
    assert.equal(waiting.find(one => one.act)?.act, 'note')
    await answer('note', fine)
    await answer('N', talk('N', turn('noted', { said: 'decided on Tuesday: keep it', words: 'Kept as a note.' })))
    const kept = parts.ol.all().find(one => one.className === 'mine kept')
    assert.equal(kept.textContent, 'decided on Tuesday: keep it')
    assert.match(parts.ol.textContent, /Kept as a note\./)
    assert.equal(box.value, '')
  },
  async 'a note while a question waits leaves the question to answer, and Ctrl with Enter keeps one'() {
    await opened('A', turn('asking', { usual: 'The last 3 took about 2 minutes each.' }))
    assert.match(parts.ol.textContent, /The last 3 took about 2 minutes each\./)
    type('note this')
    assert.equal(parts['form button'].getAttribute('aria-disabled'), 'true')
    box.heard.keydown({ key: 'Enter', ctrlKey: true, preventDefault() {} }); await settle()
    await answer('note', fine)
    await answer('A', talk('A', turn('asking'), turn('noted', { said: 'note this' })))
    assert.ok(button('approve') && button('hold'), 'the question can still be answered')
    assert.match(box.placeholder, /Answer the question above/)
  },
  async 'a talk qmcp no longer holds can be started again'() {
    await opened('A', turn('lost', { words: 'qmcp no longer holds this one.', offers: ['forget'] }))
    assert.match(parts.ol.textContent, /no longer holds/)
    assert.equal(button('forget').textContent, 'Start again')
    type('q')
    assert.equal(parts['form button'].getAttribute('aria-disabled'), 'true')
    page.click({ target: button('forget') }); await settle()
    assert.equal(waiting.find(one => one.act)?.act, 'forget')
  },
  async 'the way back goes to the press that opened the talk'() {
    await open('A')
    assert.equal(parts['[data-back]'].hidden, false)
    document.activeElement = null
    parts['[data-back]'].heard.click()
    assert.equal(document.activeElement.dataset.triage, 'A')
  },
  async 'a typed question is answered under what the model called, and a hard one can be handed on'() {
    const facts = turn('done', { answer: 'acme/kite is empty.', proposal: null })
    const tools = 'small:4b answered in 42 s. It called `repository_facts(acme/kite)` and read no file.'
    const asked = (key, ...turns) => ({ ...talk(key, ...turns), where: '', asked: true })
    await open('A'); await answer('open', fine)
    await answer('A', asked('A', facts, turn('done', { said: 'Is it used?', answer: 'No.', tools })))
    const row = parts.ol.all().find(one => one.className === 'state' && /It called/.test(one.textContent))
    assert.ok(row.all().some(one => one.tag === 'code' && one.textContent === 'repository_facts(acme/kite)'))
    assert.ok(!parts.ol.all().some(one => one.dataset.say), 'nothing to answer and nothing to hand on')
    assert.match(parts['[data-where]'].textContent, /A model read what its repository tools returned/)
    await open('B'); await answer('open', fine)
    await answer('B', asked('B', facts, turn('done', { said: 'Why?', answer: 'For a show.', tools, offers: ['hand'] })))
    const hand = parts.ol.all().find(one => one.dataset.say === 'hand')
    assert.equal(hand.textContent, 'Ask the agent that reads files')
  },
  async 'markup in an answer is text'() {
    await opened('A', turn('done', { answer: '<b>x</b> and `y`' }))
    assert.match(parts.ol.textContent, /<b>x<\/b> and y/)
    assert.ok(!readFileSync(process.argv[2], 'utf8').includes('innerHTML'))
  },
  async 'a press that cannot reach the dashboard says it is not known'() {
    await opened('A', turn('done'))
    type('hello'); await send()
    waiting.pop().fail(new Error('gone')); await settle()
    await answer('A', talk('A', turn('done')))
    assert.match(parts['[data-why]'].textContent, /may not have been sent/)
    assert.equal(box.value, 'hello')
  },
}
let failed = 0
for (const [name, step] of Object.entries(steps)) {
  fresh()
  try { await step() } catch (error) { failed += 1; console.log(`${name}: ${error.message}`) }
}
process.exit(failed ? 1 : 0)
