const assert = require('node:assert/strict')
const {reply,halls,cuts,staff} = require('./docs/dialog')
const {send} = require('./telegram')
async function test() {
  const calls = []
  async function mock(method,data) { calls.push({method,data}) }
  for (const hall of halls) {
    const [people,styles] = reply(hall).buttons
    assert.deepEqual(reply(people).buttons.slice(0,-1),staff.filter(s=>s.hall===hall).map(s=>s.name))
    assert.deepEqual(reply(styles).buttons.slice(0,-1),cuts.filter(c=>c.hall===hall).map(c=>c.name))
  }
  for (const s of staff) {
    for (const value of [s.skill,s.school,s.years,s.days])
      assert(reply(s.name).text.includes(value))
  }
  const chat = {id:1,type:'private'}
  for (const c of cuts) {
    await send({chat,text:c.name},mock)
    const {method,data} = calls.at(-1)
    assert.equal(method,'sendPhoto')
    assert(data.photo.size > 1000 && data.caption.includes(c.price))
    assert.equal(reply(c.name).photo,c.photo)
  }
  await send({chat,text:'О салоне'},mock)
  assert.equal(calls.at(-1).method,'sendPhoto')
  assert(calls.at(-1).data.reply_markup.includes('https://solodevins.github.io/solo-salon/'))
  await send({chat,text:'Запись'},mock)
  assert(calls.at(-1).data.caption.includes('8 800 600-65-16'))
  assert(!calls.at(-1).data.reply_markup.includes('https://'))
  assert(reply('Как добраться?').link.includes('yandex.ru'))
  await send({chat,text:'Каре'},async (method,data)=>{
    if (method==='sendPhoto') throw Error()
    await mock(method,data)
  })
  assert(calls.at(-1).data.text.includes('950'))
  await send({chat:{type:'group'},text:'Боб'},mock)
  assert.equal(calls.length,13)
  assert(reply('???').buttons.includes('Подбор'))
  const queries = ['до 649','до 650','мужские до 800','женские короткие до 900',
    'женские длинные','средние','короткие до 900','длинные до 700','мужские длинные до 1000','женские до 950']
  const counts = queries.map(q=>reply(q).buttons.filter(b=>cuts.some(c=>c.name===b)).length)
  assert.deepEqual(counts,[0,1,3,2,2,3,4,1,0,4])
  console.log('OK',counts)
  const times = []
  for(let i=0;i<31;i++){
    const start = performance.now()
    for(let j=0;j<1000;j++) reply(queries[j%10])
    if(i) times.push(performance.now()-start)
  }
  times.sort((a,b)=>a-b)
  console.log(JSON.stringify({min:times[0],median:(times[14]+times[15])/2,p95:times[28],max:times[29],node:process.version}))
}
test()
