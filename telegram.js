const {render} = require('./cards')
const {readFileSync} = require('node:fs')
const token = process.env.BOT_TOKEN
async function api(method, fields) {
  const data = new FormData()
  for (const [key,value] of Object.entries(fields))
    data.append(key,value)
  const response = await fetch('https://api.telegram.org/bot'+token+'/'+method,
    {method:'POST',body:data,signal:AbortSignal.timeout(40000)})
  const result = await response.json()
  if (!result.ok) {
    if (result.description?.includes('message is not modified')) return
    const error = Error(method+' '+result.error_code)
    error.code = result.error_code
    throw error
  }
  return result.result
}
const photos = new Map()
async function send(message, call = api, edit = false) {
  if (message?.chat.type !== 'private' || !message.text) return
  const {text, rows, photo} = render(message.text)
  const fields = {chat_id:message.chat.id, parse_mode:'HTML',
    reply_markup:JSON.stringify({inline_keyboard:rows})}
  try {
    const cached = photos.get(photo)
    const image = cached || new File([readFileSync(__dirname+'/docs/images/'+photo+'.jpg')],
      'style.jpg',{type:'image/jpeg'})
    let sent
    if (edit) {
      const media = {type:'photo',media:cached || 'attach://image',caption:text,parse_mode:'HTML'}
      const args = {chat_id:fields.chat_id,reply_markup:fields.reply_markup,
        message_id:message.message_id,media:JSON.stringify(media)}
      if (!cached) args.image = image
      sent = await call('editMessageMedia',args)
    } else {
      sent = await call('sendPhoto',{...fields,photo:image,caption:text})
    }
    const id = sent?.photo?.at(-1)?.file_id
    if (id) photos.set(photo,id)
    return sent
  } catch (error) {
    if (error.code === 403 || error.code === 429) throw error
    photos.delete(photo)
    if (edit) return send(message,call)
    return call('sendMessage',{...fields,text})
  }
}
async function handle(update, call = api) {
  const action = update.callback_query
  if (!action) return send(update.message,call)
  await call('answerCallbackQuery',{callback_query_id:action.id}).catch(()=>{})
  if (!action.message || !action.data) return
  return send({...action.message,text:action.data},call,true)
}
async function run() {
  if (!token) throw Error('Задайте BOT_TOKEN')
  let offset = 0
  while (true) {
    try {
      const updates = await api('getUpdates',{offset,timeout:25,allowed_updates:JSON.stringify(['message','callback_query'])})
      for (const update of updates) {
        try {
          await handle(update)
        } catch (error) {
          if (![400,403].includes(error.code)) throw error
        }
        offset = update.update_id + 1
      }
    } catch (error) {
      console.warn('Проверьте сеть и токен. Повтор через 5 секунд.')
      await new Promise(resolve => setTimeout(resolve,5000))
    }
  }
}
if (require.main === module) run()
module.exports = {send,handle}
