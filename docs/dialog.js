const site = 'https://samara.chio-chio.ru/'
const address = 'Самара, ул. Георгия Димитрова, 1А'
const map = 'https://yandex.ru/maps/51/samara/?text=' + encodeURIComponent(address)
const halls = ['Мужской зал', 'Женский зал']
const cuts = [
  ['Под машинку',650,'короткие','Ровная длина по всей голове, открытые виски.'],
  ['Кроп',750,'короткие','Текстурный верх с короткой прямой чёлкой.'],
  ['Классика',800,'средние','Боковой пробор и плавный переход к вискам.'],
  ['Андеркат',950,'средние','Удлинённый верх с зачёсом назад и короткие виски.'],
  ['Гранж',1100,'длинные','Свободные пряди до плеч с мягкой градуировкой.'],
  ['Пикси',850,'короткие','Короткий затылок и объёмная косая чёлка.'],
  ['Боб',900,'короткие','Округлый силуэт с объёмом на затылке.'],
  ['Каре',950,'средние','Чёткая линия среза до плеч без градуировки.'],
  ['Каскад',1150,'длинные','Слои разной длины придают объём у лица.'],
  ['Ровный срез',700,'длинные','Выравнивание концов с сохранением основной длины.']
].map(([name,price,length,info],photo) => ({
  name, price, length, info, photo, hall: halls[Math.floor(photo / 5)]
}))
const staff = [
  ['Илья','Короткие стрижки','6 лет','Школа барберов','пн, ср, пт'],
  ['Олег','Классика и длинные волосы','8 лет','Колледж сервиса','вт, чт, сб, вс'],
  ['Мария','Боб и пикси','5 лет','Академия красоты','вт, чт, сб'],
  ['Анна','Каре и каскад','9 лет','Колледж сервиса','пн, ср, пт, вс']
].map(([name,skill,years,school,days],i) => ({
  name, skill, years, school, days, hall: halls[Math.floor(i / 2)]
}))
const main = [...halls,'Подбор','О салоне','Запись','Как добраться?']
function answer(text, buttons = [], photo, link) {
  return {text, buttons: [...buttons,'Меню'], photo, link}
}
function select(query) {
  const hall = halls.find(h => query.includes(h.slice(0,3).toLowerCase()))
  const length = ['короткие','средние','длинные'].find(l => query.includes(l.slice(0,5)))
  const limit = query.match(/\d+/)
  if (!hall && !length && !limit) return null
  return cuts.filter(c => (!hall || c.hall === hall) &&
    (!length || c.length === length) && (!limit || c.price <= Number(limit[0])))
}
function reply(input) {
  const q = input.trim().toLowerCase().replaceAll('ё','е')
  if (['меню','/start','/help','/menu','привет'].includes(q))
    return {text:'Выберите зал или напишите пожелания. Например, «женские короткие до 900».\nЦены и графики приведены для примера.', buttons:main}
  if (q === 'подбор')
    return answer('Укажите зал, длину и бюджет в рублях. Любой параметр можно пропустить.', ['Мужские до 800','Женские длинные','Короткие до 900'])
  if (/добрат|адрес|карт|проезд/.test(q)) return answer(address,[],undefined,map)
  if (/запис|телефон|контакт/.test(q))
    return answer('Запись через сайт Чио Чио. Выберите филиал и уточните время и цену. Справочная сети 8 800 600-65-16.',[],undefined,site)
  if (/салон|сайт/.test(q))
    return answer('Чио Чио • Самара\nМужские и женские стрижки. Интерьер сгенерирован.', ['Запись','Как добраться?'],10,site)
  for (const hall of halls) {
    if (q === hall.toLowerCase())
      return answer(hall + ' • выберите раздел', ['Мастера · '+hall,'Стрижки · '+hall])
    if (q === 'мастера · '+hall.toLowerCase())
      return answer(hall,staff.filter(s => s.hall === hall).map(s => s.name),undefined)
  }
  const master = staff.find(s => s.name.toLowerCase() === q)
  if (master)
    return answer([master.name, master.skill,'Стаж — '+master.years,
      'Обучение — '+master.school, master.days+' • 10:00–19:00'].join('\n'),[master.hall,'Запись'])
  const cut = cuts.find(c => c.name.toLowerCase() === q)
  if (cut)
    return answer(cut.name+' • '+cut.price+' ₽\n'+cut.info+'\n'+cut.hall,
      ['Мастера · '+cut.hall,'Запись',cut.hall],cut.photo)
  const found = select(q)
  if (!found) return answer('Выберите зал или уточните запрос.',main)
  if (!found.length) return answer('Совпадений нет. Измените длину или бюджет.',['Подбор'])
  return answer(found.map(c => c.name+' — '+c.price+' ₽').join('\n'),found.map(c => c.name))
}
if (typeof module !== 'undefined') module.exports = {reply, cuts, staff, halls, select}
