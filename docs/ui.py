from browser import document, html
from dialog import buttons, reply

chat = document["chat"]
panel = document["panel"]
field = document["input"]


def show(query=""):
    if query:
        bubble = html.ARTICLE(Class="user")
        bubble.text = query
        chat <= bubble
    view = reply(query or "/start")
    card = html.ARTICLE()
    if view["photo"] != 10:
        image = "images/" + str(view["photo"]) + ".jpg"
        card <= html.IMG(src=image, alt=view["title"], width=178, height=178)
    card <= html.B(view["title"]) + html.BR() + view["body"]
    chat <= card
    panel.clear()
    for row in view["rows"]:
        for label, action in buttons(row):
            if action.startswith("https://"):
                panel <= html.A(label, href=action, target="_blank", rel="noopener")
            else:
                button = html.BUTTON(label)
                button.bind("click", lambda event, value=action: show(value))
                panel <= button
    chat.scrollTop = chat.scrollHeight


def submit(event):
    event.preventDefault()
    if field.value.strip():
        show(field.value.strip())
    field.value = ""


document["request"].bind("submit", submit)
show()
