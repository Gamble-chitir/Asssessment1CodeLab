import tkinter as tk
import random

tab67 = tk.Tk()
tab67.title("Maths Quiz")
tab67.geometry("450x400")
tab67.configure(bg='#E6E6FA')

score = 0
question_num = 0
attempt = 1
difficulty = 1
no1 = 0
no2 = 0
op = "+"
answer = 0

def displayMenu():
    clear_screen()
    header("Math Quiz Brought to you by Pen")
    tk.Label(
        tab67, text="Choose a difficulty below.",
        font=('Verdana', 12),
        bg='#E6E6FA', fg='#2D1B4E',
        wraplength=420, height=1
    ).pack(expand=True)

    tk.Button(tab67, text="Easy = Cool ka lang", width=26, height=2,
              font=('Verdana', 11, 'bold'),
              bg='#FFFFFF', fg='#2D1B4E',
              relief="solid", bd=2, cursor="hand2",
              command=easy).pack(expand=True)
    tk.Button(tab67, text="Moderate = Ako na lang", width=26, height=2,
              font=('Verdana', 11, 'bold'),
              bg='#FFFFFF', fg='#2D1B4E',
              relief="solid", bd=2, cursor="hand2",
              command=moderate).pack(expand=True)
    tk.Button(tab67, text="Advanced = Maghabol ka", width=26, height=2,
              font=('Verdana', 11, 'bold'),
              bg='#FFFFFF', fg='#2D1B4E',
              relief="solid", bd=2, cursor="hand2",
              command=advanced).pack(expand=True)

def header(text):
    bar = tk.Frame(tab67, bg='#6F42A6', height=70)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    tk.Label(
        bar, text=text,
        font=('Georgia', 16, 'bold'),
        bg='#6F42A6', fg='white',
        wraplength=420, height=2
    ).pack(expand=True)

def easy():
    start_quiz(1)


def moderate():
    start_quiz(2)


def advanced():
    start_quiz(3)


def start_quiz(level):
    global difficulty, score, question_num
    difficulty = level
    score = 0
    question_num = 0
    next_question()


def randomInt(level):
    if level == 1:
        return random.randint(1, 9)
    elif level == 2:
        return random.randint(10, 99)
    else:
        return random.randint(1000, 9999)


def next_question():
    global question_num, attempt, no1, no2, op, answer

    if question_num == 10:
        displayResults()
        return

    question_num += 1
    attempt = 1
    no1 = randomInt(difficulty)
    no2 = randomInt(difficulty)
    op = random.choice(["+", "-"])

    if op == "+":
        answer = no1 + no2
    else:
        answer = no1 - no2

    displayProblem()

def displayProblem():
    global entry, feedback_label, submit_button

    clear_screen()
    header(f"Question {question_num} of 10     Score: {score}")

    if difficulty == 1:
        level_text = "Easy Level"
    elif difficulty == 2:
        level_text = "Moderate Level"
    else:
        level_text = "Advanced Level"
    tk.Label(
        tab67, text=level_text,
        font=('Verdana', 10, 'bold'),
        bg='#E6E6FA', fg='#6F42A6',
        wraplength=420, height=1
    ).pack(expand=True)

    card = tk.Frame(tab67, width=340, height=100,
         bg='#FFFFFF',
         highlightbackground='#6F42A6', highlightthickness=3)
    card.pack(expand=True)
    card.pack_propagate(False)
    tk.Label(
        card, text=f"{no1} {op} {no2} =",
        font=('Georgia', 28, 'bold'),
        bg='#FFFFFF', fg='#2D1B4E',
        wraplength=320, height=1
    ).pack(expand=True)

    entry = tk.Entry(tab67, font=('Verdana', 16), width=10, justify="center",
    relief="solid", bd=2)
    entry.pack(expand=True)
    entry.focus()
    entry.bind("<Return>", check_answer)

    submit_button = tk.Button(tab67, text="Submit",
    font=('Verdana', 12, 'bold'), width=14,
    bg='#6F42A6', fg='white',
    relief="flat", cursor="hand2", command=check_answer)
    submit_button.pack(expand=True)

    feedback_label = tk.Label(
        tab67, text="",
        font=('Verdana', 11, 'bold'),
        bg='#E6E6FA', fg='#2D1B4E',
        wraplength=420, height=2
    )
    feedback_label.pack(expand=True)

def check_answer(event=None):
    global score, attempt

    if str(entry["state"]) == "disabled":
        return

    try:
        user_answer = int(entry.get())
    except ValueError:
        feedback_label.config(text="Please type a whole number", fg="#A35200")
        return

    if isCorrect(user_answer, answer):
        if attempt == 1:
            score += 10
        else:
            score += 5
        go_to_next()
    else:
        if attempt == 1:
            attempt = 2
            entry.delete(0, tk.END)
        else:
            go_to_next()

def isCorrect(user_answer, correct_answer):
    if user_answer == correct_answer:
        feedback_label.config(text="Correct!", fg="#1B7F3A")
        return True
    else:
        if attempt == 1:
            feedback_label.config(text="Mali ka boi one more chance!", fg="#B00020")
        else:
            feedback_label.config(text=f"basic answer di alam? the answer is {correct_answer}", fg="#B00020")
        return False

def displayResults():
    clear_screen()

    if score > 90:
        rank = "A+"
    elif score > 80:
        rank = "A"
    elif score > 70:
        rank = "B"
    elif score > 60:
        rank = "C"
    elif score > 50:
        rank = "D"
    else:
        rank = "F"

    header("QUIZ FINISHED")
    tk.Label(
        tab67, text=f"Your score: {score} / 100",
        font=('Verdana', 14),
        bg='#E6E6FA', fg='#2D1B4E',
        wraplength=420, height=1
    ).pack(expand=True)

    card = tk.Frame(tab67, width=160, height=100,
                    bg='#FFFFFF',
                    highlightbackground='#6F42A6', highlightthickness=3)
    card.pack(expand=True)
    card.pack_propagate(False)
    tk.Label(
        card, text=rank,
        font=('Georgia', 36, 'bold'),
        bg='#FFFFFF', fg='#6F42A6',
        wraplength=140, height=1
    ).pack(expand=True)

    tk.Label(
        tab67, text="Would you like to play again?",
        font=('Verdana', 12),
        bg='#E6E6FA', fg='#2D1B4E',
        wraplength=420, height=1
    ).pack(expand=True)

    buttons = tk.Frame(tab67, bg='#E6E6FA')
    buttons.pack(expand=True)
    tk.Button(buttons, text="Yes", width=10,
              font=('Verdana', 12, 'bold'),
              bg='#6F42A6', fg='white',
              relief="flat",
              command=displayMenu).pack(side="left", padx=10)
    tk.Button(buttons, text="No", width=10,
              font=('Verdana', 12, 'bold'),
              bg='#FFFFFF', fg='#2D1B4E',
              relief="solid", bd=2,
              command=tab67.destroy).pack(side="left", padx=10)

def go_to_next():
    entry.config(state="disabled")
    submit_button.config(state="disabled")
    tab67.after(1500, next_question)

def clear_screen():
    for widget in tab67.winfo_children():
        widget.destroy()


displayMenu()
tab67.mainloop()
