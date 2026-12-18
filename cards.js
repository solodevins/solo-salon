const {reply, cuts, staff, halls} = require('./docs/dialog')
const commands = {'/find':'Подбор','/map':'Как добраться?','/book':'Запись','/masters':'Мастера'}
const button = (text, callback_data = text) => ({text,callback_data})
const home = button('⌂  Главное меню','Меню')
const book = { ...button('Записаться','Запись'),style:'success' }
const find = { ...button('✦  Подобрать стрижку','Подбор'),style:'primary' }
const location = button('📍 Как добраться','Как добраться?')
const main = [halls.map(h=>button(h)),[find],[button('О салоне'),location],[book]]
function card(text, rows, photo=10) {
  return {text, rows, photo}
}
function render(input) {
  const query = input.trim().toLowerCase()
  const key = commands[query] || input.trim()
  const result = reply(key)
  if (['меню','/start','/menu','/help','привет'].includes(query))
    return card('<b>SOLO  ·  Самара</b>\n\nВыберите зал или напишите, какую стрижку ищете. Например, <i>«короткие до 900»</i>.\n\n<blockquote>Цены и профили мастеров демонстрационные.</blockquote>',main)
  if (key.toLowerCase()==='мастера')
    return card('<b>Наши мастера</b>\n\nВыберите зал, чтобы посмотреть график и опыт мастеров.',[halls.map(h=>button(h,'Мастера · '+h)),[home]])
  if (key.toLowerCase()==='подбор')
    return card('<b>✦  Подбор стрижки</b>\n\nНапишите желаемую длину, зал и максимальную цену в рублях. Можно указать только один параметр.\n\n<b>Попробуйте готовый запрос</b>',[...result.buttons.slice(0,-1).map(t=>[button(t)]),[home]])
  if (result.link) {
    const link = text => ({text,url:result.link,style:'primary'})
    if (result.link.includes('yandex.ru'))
      return card('<b>📍 Как добраться</b>\n\n'+result.text,[[link('Открыть Яндекс Карты')],[book,home]])
    if (result.photo===10)
      return card('<b>О салоне  ·  Самара</b>\n\nМужские и женские стрижки в Самаре. Запись через сайт «Чио Чио».\n\n'+reply('адрес').text+'\n<i>Интерьер создан с помощью ИИ.</i>',[[link('Сайт «Чио Чио»')],[location,book],[home]])
    return card('<b>Запись на стрижку</b>\n\nВыберите филиал на сайте сети и уточните цену и свободное время.\n\nСправочная «Чио Чио»\n<b>8 800 600-65-16</b>',[[link('Перейти к записи ↗')],[location,home]])
  }
  const master = staff.find(m=>m.name.toLowerCase()===query)
  if (master)
    return card('<b>'+master.name+'  ·  '+master.hall+'</b>\n'+master.skill+'\n\n<b>Стаж</b>   '+master.years+'\n<b>Обучение</b>   '+master.school+'\n\n<b>Рабочие дни</b>\n'+master.days+'   ·   10:00–19:00',[[book],[button('‹ Мастера','Мастера · '+master.hall),home]])
  const cut = cuts[result.photo]
  if (cut) {
    const group = cuts.filter(c=>c.hall===cut.hall)
    const index = group.indexOf(cut)
    const previous = group[(index+group.length-1)%group.length]
    const next = group[(index+1)%group.length]
    return card('<b>'+cut.name+'   ·   '+cut.price+' ₽</b>\n'+cut.hall+'   ·   '+(index+1)+' из '+group.length+'\n\n'+cut.info,
      [[button('‹ '+previous.name,previous.name),button(next.name+' ›',next.name)],
       [button('Все стрижки','Стрижки · '+cut.hall),button('Мастера','Мастера · '+cut.hall)],[home,book]],cut.photo)
  }
  for (const hall of halls) {
    const people = staff.filter(s=>s.hall===hall)
    const styles = button('✂️ Стрижки','Стрижки · '+hall)
    if (query===hall.toLowerCase())
      return card('<b>'+hall+'</b>\n\n5 стрижек   ·   2 мастера\nВыберите раздел, чтобы посмотреть цены или расписание.',[[styles,button('Мастера','Мастера · '+hall)],[home]],hall===halls[0]?1:6)
    if (query==='мастера · '+hall.toLowerCase())
      return card('<b>'+hall+'  ·  Мастера</b>\n\n'+people.map(s=>'<b>'+s.name+'</b>   ·   '+s.years+'\n'+s.skill+'\n'+s.days+'   ·   10:00–19:00').join('\n\n'),[people.map(s=>button(s.name)),[styles,home]])
  }
  const matches = cuts.filter(c=>result.buttons.includes(c.name))
  if (matches.length)
    return card('<b>Стрижки  ·  '+matches.length+'</b>\n\nВыберите название, чтобы открыть фото и описание.',[...matches.map(c=>[button(c.name+'   ·   '+c.price+' ₽',c.name)]),[find],[home]],matches[0].photo)
  if (result.buttons.includes('Подбор') && result.buttons.length===2)
    return card('<b>Подходящих стрижек пока нет</b>\n\nПопробуйте изменить длину или увеличить бюджет.',[[find],[home]])
  return card('<b>Уточните запрос</b>\n\nВведите название стрижки или выберите раздел.',main)
}
module.exports={render}
