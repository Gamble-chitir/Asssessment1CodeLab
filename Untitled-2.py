import tkinter as tk
import random
import glob
from PIL import Image, ImageTk

jokes = []
with open("C:/Users/LENOVO/OneDrive/Desktop/LVL5/txt/randomJokes.txt", "r") as file:
    for line in file:
        line = line.strip()
        if "?" in line:
            if line.startswith("- "):
                line = line[2:]
            setup, punchline = line.split("?", 1)
            jokes.append((setup + "?", punchline))

current_joke = None
folder = "C:/Users/LENOVO/OneDrive/Desktop/LVL5/funnypics/"
pictures = glob.glob(folder + "*.jpeg") + glob.glob(folder + "*.jpg") + glob.glob(folder + "*.png")
popup = None

tab67 = tk.Tk()
tab67.title("Pen Joke Teller")
tab67.geometry("420x440")
tab67.config(bg='#800000')

title = tk.Label(
    tab67, text="Funny Jokes!",
    font=('Verdana', 22, 'bold'),
    bg='#800000', fg='#E6E6FA'
)
title.pack(pady=15)

joke_button = tk.Button(
    tab67, text="Desarapen tell a joke please!",
    font=('Verdana', 14, 'bold'),
    bg='#FF6767', fg='#E6E6FA',
    width=28, height=2,
    command=lambda: tell_joke()
)
joke_button.pack(pady=5)

card = tk.Frame(
    tab67,
    bg='#FF6767',
    width=370, height=160
)
card.pack(pady=10)
card.pack_propagate(False)

setup_label = tk.Label(
    card, text="Press the button to hear a joke!",
    font=('Verdana', 11),
    bg='#FF6767', fg='#E6E6FA',
    wraplength=330
)
setup_label.pack(pady=20)

punchline_label = tk.Label(
    card, text="",
    font=('Verdana', 13, 'bold'),
    bg='#FF6767', fg='#E6E6FA',
    wraplength=330
)
punchline_label.pack(pady=5)

row = tk.Frame(tab67, bg='#800000')
row.pack(pady=5)

punchline_button = tk.Button(
    row, text="Show Punchline",
    font=('Verdana', 12),
    bg='#FF6767', fg='#E6E6FA',
    width=17, height=2,
    state="disabled",
    command=lambda: show_punchline()
)
punchline_button.pack(side="left", padx=5)

next_button = tk.Button(
    row, text="Next  >",
    font=('Verdana', 12),
    bg='#FF6767', fg='#E6E6FA',
    width=17, height=2,
    state="disabled",
    command=lambda: tell_joke()
)
next_button.pack(side="left", padx=5)

quit_button = tk.Button(
    tab67, text="X",
    font=('Verdana', 12, 'bold'),
    bg='#FF6767', fg='#E6E6FA',
    width=3,
    command=tab67.destroy
)
quit_button.place(relx=1.0, x=-10, y=15, anchor="ne")


def tell_joke():
    global current_joke
    if popup is not None:
        popup.destroy()
    current_joke = random.choice(jokes)
    jokes.remove(current_joke)
    setup_label.config(
        text=current_joke[0],
        font=('Verdana', 14, 'bold'),
        fg='#E6E6FA'
    )
    punchline_label.config(text="")
    punchline_button.config(state="normal")
    joke_button.config(state="disabled")
    next_button.config(state="disabled")


def show_punchline():
    punchline_label.config(text=current_joke[1].strip())
    punchline_button.config(state="disabled")
    if jokes:
        tab67.after(2500, enable_next)
    else:
        tab67.after(3000, tab67.destroy)
    show_picture()


def enable_next():
    next_button.config(state="normal")


def show_picture():
    global popup
    if not pictures:
        print("No pictures found in:", folder)
        return
    image = Image.open(random.choice(pictures))
    image.thumbnail((300, 300))
    popup = tk.Toplevel(tab67)
    picture = ImageTk.PhotoImage(image)
    label = tk.Label(popup, image=picture)
    label.image = picture
    label.pack()
    popup.lift()
    popup.after(2500, popup.destroy)


tab67.mainloop()