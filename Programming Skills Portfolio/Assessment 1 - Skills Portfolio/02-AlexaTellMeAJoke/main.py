"""Exercise 2 - Alexa Tell Me a Joke"""

from tkinter import *
from tkinter import messagebox
import os
import random

SCRIPT_FOLDER = os.path.dirname(os.path.abspath(__file__))  # folder where this file is saved
JOKES_FILE = os.path.join(SCRIPT_FOLDER, "..", "A1 - Resources", "randomJokes.txt")  # path to the jokes file, built from this file's own folder

# fonts
FONT_DISPLAY = "Segoe UI Black"
FONT_HEAD = "Segoe UI Semibold"
FONT_BODY = "Segoe UI"
FONT_SERIF = "Georgia"



def loadJokes():
    """reading the jokes file and returning a list of [setup, punchline] pairs."""
    jokeList = []
    if not os.path.exists(JOKES_FILE):
        messagebox.showerror("File not found", f"Could not find the jokes file:\n{JOKES_FILE}")
        return jokeList
    with open(JOKES_FILE) as file_handler:
        lines = file_handler.readlines()

    for line in lines:
        line = line.rstrip()
        if "?" in line:
            parts = line.split("?", 1)  # split at the first ? only
            setup = parts[0].strip() + "?"
            punchline = parts[1].strip()
            if punchline != "":  # skip lines with no punchline
                jokeList.append([setup, punchline])
    return jokeList


# window setup
root = Tk()
root.title("Alexa tell me a Joke")
root.geometry("620x640")
root.resizable(0, 0)
root.config(bg="#fff8fc")

jokes = loadJokes()
deck = []
currentJoke = []
quitChoice = False

# header banner
Frame(root, bg="#ffd6e7").place(x=0, y=0, width=620, height=102)
Label(root, text="JOKE ASSISTANT 😜", font=(FONT_DISPLAY, 26), bg="#ffd6e7", fg="#5b3a6e").place(relx=0.5, y=38, anchor=CENTER)
Label(root, text="Ask me for a joke... if you dare", font=(FONT_SERIF, 11, "italic"),
      bg="#ffd6e7", fg="#9b7ab3").place(relx=0.5, y=74, anchor=CENTER)
for number, colour in enumerate(("#9fe3cb", "#bde0fe", "#c9a8ee")):
    Frame(root, bg=colour).place(x=number * 207, y=102, width=207, height=6)

panel = Frame(root, bg="#fff8fc")
panel.place(x=0, y=108, width=620, height=532)


def makeCard(parent, x, y, width, height):
    """making a white card with a pink shadow behind it."""
    Frame(parent, bg="#efd9ee").place(x=x + 4, y=y + 5, width=width, height=height)
    card = Frame(parent, bg="#FFFFFF")
    card.place(x=x, y=y, width=width, height=height)
    return card

setupCard = makeCard(panel, 40, 24, 540, 130)
Label(setupCard, text="?", font=(FONT_DISPLAY, 70), bg="#FFFFFF", fg="#f7eaf6").place(relx=1, x=-14, y=-8, anchor=NE)
Label(setupCard, text="THE SETUP", font=(FONT_HEAD, 8), bg="#FFFFFF", fg="#b07fd8").place(x=22, y=12)
setupLabel = Label(setupCard, text="Press the button to hear a joke!", font=(FONT_SERIF, 17),
                   bg="#FFFFFF", fg="#5b3a6e", wraplength=420, justify=LEFT, anchor=NW)
setupLabel.place(x=22, y=38)

# punchline card
punchCard = makeCard(panel, 40, 174, 540, 130)
Label(punchCard, text="!", font=(FONT_DISPLAY, 70), bg="#FFFFFF", fg="#f7eaf6").place(relx=1, x=-20, y=-8, anchor=NE)
Label(punchCard, text="THE PUNCHLINE", font=(FONT_HEAD, 8), bg="#FFFFFF", fg="#e0457b").place(x=22, y=12)
punchlineLabel = Label(punchCard, text="", font=(FONT_SERIF, 17, "bold italic"), bg="#FFFFFF", fg="#e0457b",
                       wraplength=420, justify=LEFT, anchor=NW)
punchlineLabel.place(x=22, y=38)

counterLabel = Label(panel, text="", font=(FONT_BODY, 10), bg="#fff8fc", fg="#9b7ab3")
counterLabel.place(relx=0.5, y=328, anchor=CENTER)


def addHover(button, normalColour, hoverColour):
    """changing the button's color when the mouse is over it."""
    def enter(event):
        if str(button["state"]) == "normal":
            button.config(bg=hoverColour)

    def leave(event):
        if str(button["state"]) == "normal":
            button.config(bg=normalColour)

    button.bind("<Enter>", enter)
    button.bind("<Leave>", leave)


def makeButton(text, colour, hoverColour, command, fontSize=12):
    """creating a consistently styled button."""
    button = Button(panel, text=text, font=(FONT_HEAD, fontSize), bg=colour, fg="#5b3a6e",
                    activebackground="#ff9ebb", activeforeground="#5b3a6e", disabledforeground="#b9a6cf",
                    bd=0, cursor="hand2", command=command)
    addHover(button, colour, hoverColour)
    return button


# actions
def pickJoke():
    """picking a random joke before it repeats."""
    global deck
    if len(deck) == 0:
        deck = jokes[:]  # copy, so the original list is kept
        random.shuffle(deck)  # no joke repeats until all are told
    return deck.pop()


def tellJoke():
    """showing the setup of a new random joke and hiding the old punchline."""
    global currentJoke
    currentJoke = pickJoke()
    punchlineLabel.config(text="")
    setupLabel.config(text=currentJoke[0])
    counterLabel.config(text=f"Joke {len(jokes) - len(deck)} of {len(jokes)}")
    punchlineButton.config(state=NORMAL, bg="#9fe3cb")
    nextButton.config(state=NORMAL, bg="#c9a8ee")


def showPunchline():
    """showing the punchline below the setup."""
    if currentJoke != []:
        punchlineLabel.config(text=currentJoke[1])
        punchlineButton.config(state=DISABLED, bg="#efe6f7")


def confirmQuit(message):
    """custom confirmation before quitting the app."""
    global quitChoice
    quitChoice = False
    box = Toplevel(root)
    box.title("Quit?")
    box.config(bg="#fff8fc" )
    box.resizable(0, 0)
    width = 410
    height = 220
    left = root.winfo_x() + (root.winfo_width() - width) // 2
    top = root.winfo_y() + (root.winfo_height() - height) // 2
    box.geometry(f"{width}x{height}+{left}+{top}")
    box.transient(root)
    box.grab_set()

    for number, colour in enumerate(("#b8ecd8", "#cdb4ff", "#ffc8dd")):
        Frame(box, bg=colour).place(x=number * 137, y=0, width=137, height=8)
    Label(box, text="Leaving so soon? 💕", font=(FONT_HEAD, 17), bg="#fff8fc", fg="#5b3a6e").place(relx=0.5, y=52, anchor=CENTER)
    Label(box, text=message, font=(FONT_BODY, 11), bg="#fff8fc", fg="#4a4770", wraplength=350,
          justify=CENTER).place(relx=0.5, y=106, anchor=CENTER)

    stayButton = Button(box, text="Stay", font=(FONT_HEAD, 11), bg="#b8ecd8", fg="#5b3a6e",
                            activebackground="#9fe0c8", bd=0, cursor="hand2", command=box.destroy)
    stayButton.place(x=34, y=156, width=160, height=40)
    yesButton = Button(box, text="Yes, quit", font=(FONT_HEAD, 11), bg="#ffc8dd", fg="#5b3a6e",
                           activebackground="#ffb3d1", bd=0, cursor="hand2", command=lambda: chooseQuit(box))
    yesButton.place(x=216, y=156, width=160, height=40)
    addHover(stayButton, "#b8ecd8", "#9fe0c8")
    addHover(yesButton, "#ffc8dd", "#ffb3d1")

    box.protocol("WM_DELETE_WINDOW", box.destroy)
    box.bind("<Escape>", lambda event: box.destroy())
    stayButton.focus_set()
    root.wait_window(box)
    return quitChoice


def chooseQuit(box):
    """if the user pressed 'Yes, quit' in the confirmation box."""
    global quitChoice
    quitChoice = True
    box.destroy()


def quitApp():
    """asking for the confirmation before closing the program."""
    if confirmQuit("Are you sure you want to quit the joke assistant?"):
        root.destroy()

# buttons
tellButton = makeButton("Alexa, tell me a Joke", "#ff9ebb", "#ff86a9", tellJoke, 14)
tellButton.place(relx=0.5, y=372, anchor=CENTER, width=380, height=52)

punchlineButton = makeButton("Show Punchline", "#9fe3cb", "#85d9bd", showPunchline)
punchlineButton.place(x=100, y=420, width=200, height=44)
punchlineButton.config(state=DISABLED, bg="#efe6f7")

nextButton = makeButton("Next Joke", "#c9a8ee", "#b895e6", tellJoke)
nextButton.place(x=320, y=420, width=200, height=44)
nextButton.config(state=DISABLED, bg="#efe6f7")

quitButton = makeButton("Quit", "#bde0fe", "#a2d2ff", quitApp, 11)
quitButton.place(relx=0.5, y=494, anchor=CENTER, width=120, height=34)

if len(jokes) == 0:
    setupLabel.config(text="No jokes available.")
    tellButton.config(state=DISABLED)
    
root.protocol("WM_DELETE_WINDOW", quitApp)
root.mainloop()