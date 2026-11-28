"""Exercise 1 - Maths Quiz"""

from tkinter import *
from tkinter import ttk
import random

QUESTIONS_PER_GAME = 10
POINTS_FIRST_TRY = 10
POINTS_SECOND_TRY = 5
MAX_SCORE = QUESTIONS_PER_GAME * POINTS_FIRST_TRY  # max score for answering all questions at the first attempt

# fonts 
FONT_DISPLAY = "Segoe UI Black"
FONT_HEAD = "Segoe UI Semibold"
FONT_BODY = "Segoe UI"
FONT_SERIF = "Georgia"

LEVELS = {
    1: ["Easy", 1, 9, "#9fe3cb", 15, "Single-digit Numbers", "#85d9bd"],
    2: ["Moderate", 10, 99, "#ffc99a", 25, "Double-digit Numbers", "#ffb97e"],
    3: ["Advanced", 1000, 9999, "#ff9ebb", 45, "Four-digit Numbers", "#ff86a9"],
}

# (minimum score)
RANKS = [(91, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (0, "F")]
PIP_COLOURS = {"pending": "#efd9ee", "current": "#b07fd8", "full": "#9fe3cb", "half": "#ffc99a", "miss": "#ff9ebb"}

FRAME_Y = 108
FRAME_WIDTH = 520
FRAME_HEIGHT = 532

level = 1
score = 0
questionNumber = 0
attempt = 1
num1 = 0
num2 = 0
operation = "+"
locked = False
timeLeft = 0
timerJob = None
nextJob = None
totalSeconds = 0.0
results = []
paused = False
quitChoice = False
gameInProgress = False


def randomInt(chosenLevel):
    """returning the random whole number for the chosen difficulty level."""
    smallest = LEVELS[chosenLevel][1]
    largest = LEVELS[chosenLevel][2]
    return random.randint(smallest, largest)


def decideOperation():
    """randomly deciding either addition or subtraction."""
    return random.choice(["+", "-"])


def calculateAnswer(first, second, symbol):
    """working out the correct answer for a problem."""
    if symbol == "+":
        return first + second
    return first - second


def getRank(finalScore):
    """turn the final score into a letter rank (A+ over 90)."""
    for minimum, rank in RANKS:
        if finalScore >= minimum:
            return rank
    return "F"


def formatTime(seconds):
    """formatting the total time taken into minutes and seconds."""
    seconds = int(round(seconds))
    return f"{seconds // 60}m {seconds % 60:02d}s"


root = Tk()
root.title("Maths Quiz")
root.geometry("520x640")
root.resizable(0, 0)
root.config(bg="#fff8fc")


style = ttk.Style()
style.theme_use("clam")
style.configure("Timer.Horizontal.TProgressbar", troughcolor="#efd9ee", background="#9fe3cb",
                bordercolor="#efd9ee", lightcolor="#9fe3cb", darkcolor="#9fe3cb", thickness=12)

# header banner 
Frame(root, bg="#ffd6e7").place(x=0, y=0, width=520, height=FRAME_Y - 6)
Label(root, text="MATHS QUIZ 🔢", font=(FONT_DISPLAY, 28), bg="#ffd6e7", fg="#5b3a6e").place(relx=0.5, y=40, anchor=CENTER)
Label(root, text="Test your mental arithmetic against the clock", font=(FONT_SERIF, 11, "italic"),
      bg="#ffd6e7", fg="#9b7ab3").place(relx=0.5, y=76, anchor=CENTER)
for number, colour in enumerate(("#9fe3cb", "#bde0fe", "#c9a8ee")):
    Frame(root, bg=colour).place(x=number * 174, y=FRAME_Y - 6, width=174, height=6)


menuFrame = Frame(root, bg="#fff8fc")
quizFrame = Frame(root, bg="#fff8fc")
resultFrame = Frame(root, bg="#fff8fc")
for page in (menuFrame, quizFrame, resultFrame):
    page.place(x=0, y=FRAME_Y, width=FRAME_WIDTH, height=FRAME_HEIGHT)


def switchToFrame(frame):
    """switching between the menu, quiz and results pages."""
    frame.tkraise()


def makeCard(parent, x, y, width, height):
    """creating a card with a shadow effect."""
    Frame(parent, bg="#efd9ee").place(x=x + 4, y=y + 5, width=width, height=height)
    card = Frame(parent, bg="#FFFFFF")
    card.place(x=x, y=y, width=width, height=height)
    return card


def addHover(button, normalColour, hoverColour):
    """Change a button's colour when the mouse enters / leaves (event binding)."""
    button.bind("<Enter>", lambda event: button.config(bg=hoverColour))
    button.bind("<Leave>", lambda event: button.config(bg=normalColour))


# menu page
Label(menuFrame, text="Choose your level", font=(FONT_HEAD, 20), bg="#fff8fc", fg="#5b3a6e").place(relx=0.5, y=40, anchor=CENTER)
Label(menuFrame, text="Harder levels use bigger numbers and give you more time", font=(FONT_BODY, 10),
      bg="#fff8fc", fg="#9b7ab3").place(relx=0.5, y=72, anchor=CENTER)

for number, details in LEVELS.items():
    buttonY = 112 + (number - 1) * 100
    Frame(menuFrame, bg="#efd9ee").place(x=64, y=buttonY + 5, width=396, height=82)       # shadow
    levelButton = Button(
        menuFrame,
        text=f"{number}.  {details[0]}\n{details[5]}   |   {details[4]}s per question",
        font=(FONT_HEAD, 12), bg=details[3], fg="#5b3a6e", activebackground=details[6], activeforeground="#5b3a6e",
        bd=0, cursor="hand2", justify=CENTER,
        command=lambda chosen=number: startQuiz(chosen),  # chosen=number so each button remembers its own level
    )
    levelButton.place(x=60, y=buttonY, width=396, height=82)
    addHover(levelButton, details[3], details[6])

menuQuitButton = Button(menuFrame, text="Quit", font=(FONT_HEAD, 11), bg="#ffc8dd", fg="#5b3a6e",
                        activebackground="#ff9ebb", activeforeground="#5b3a6e", bd=0, cursor="hand2",
                        command=lambda: quitGame())
menuQuitButton.place(relx=0.5, y=436, anchor=CENTER, width=140, height=36)
addHover(menuQuitButton, "#ffc8dd", "#ffb3d1")

Label(menuFrame, text="10 questions   |   10 points first try   |   5 points second try",
      font=(FONT_BODY, 9), bg="#fff8fc", fg="#9b7ab3").place(relx=0.5, y=480, anchor=CENTER)

# quiz page
levelChip = Label(quizFrame, text="", font=(FONT_HEAD, 9), bg="#9fe3cb", fg="#5b3a6e", padx=10, pady=3)
levelChip.place(x=24, y=18)
questionLabel = Label(quizFrame, text="", font=(FONT_HEAD, 12), bg="#fff8fc", fg="#5b3a6e")
questionLabel.place(relx=0.5, y=30, anchor=CENTER)
scoreLabel = Label(quizFrame, text="Score 0", font=(FONT_HEAD, 12), bg="#fff8fc", fg="#b07fd8")
scoreLabel.place(x=496, y=30, anchor=E)

pips = []
for number in range(QUESTIONS_PER_GAME):
    pip = Frame(quizFrame, bg="#efd9ee")
    pip.place(x=24 + number * 48, y=58, width=40, height=8)
    pips.append(pip)

# countdown timer
Label(quizFrame, text="TIME LEFT", font=(FONT_BODY, 8), bg="#fff8fc", fg="#9b7ab3").place(x=26, y=84)
timeLabel = Label(quizFrame, text="", font=(FONT_DISPLAY, 14), bg="#fff8fc", fg="#2f9e82")
timeLabel.place(x=494, y=92, anchor=E)
timerBar = ttk.Progressbar(quizFrame, style="Timer.Horizontal.TProgressbar", orient="horizontal",
                           length=470, mode="determinate", maximum=100)
timerBar.place(x=24, y=110, width=472)

problemCard = makeCard(quizFrame, 40, 146, 440, 120)
problemLabel = Label(problemCard, text="", font=(FONT_DISPLAY, 38), bg="#FFFFFF", fg="#5b3a6e")
problemLabel.place(relx=0.5, rely=0.5, anchor=CENTER)


entryBorder = Frame(quizFrame, bg="#b07fd8")
entryBorder.place(relx=0.5, y=312, anchor=CENTER, width=210, height=56)
answerEntry = Entry(entryBorder, font=(FONT_HEAD, 24), justify=CENTER, bd=0, bg="#FFFFFF", fg="#5b3a6e", insertbackground="#5b3a6e")
answerEntry.place(x=2, y=2, width=206, height=52)

submitButton = Button(quizFrame, text="Submit answer", font=(FONT_HEAD, 13), bg="#c9a8ee", fg="#5b3a6e",
                      activebackground="#ff9ebb", activeforeground="#5b3a6e", bd=0, cursor="hand2",
                      command=lambda: submitAnswer())
submitButton.place(relx=0.5, y=378, anchor=CENTER, width=210, height=44)
addHover(submitButton, "#c9a8ee", "#b895e6")

feedbackLabel = Label(quizFrame, text="", font=(FONT_HEAD, 12), bg="#fff8fc", fg="#2f9e82", wraplength=440)
feedbackLabel.place(relx=0.5, y=436, anchor=CENTER)
Label(quizFrame, text="Tip: press Enter to submit", font=(FONT_SERIF, 10, "italic"), bg="#fff8fc", fg="#9b7ab3").place(
    relx=0.5, y=470, anchor=CENTER)

# quit button during the quiz
quizQuitButton = Button(quizFrame, text="Quit quiz", font=(FONT_HEAD, 10), bg="#ffc8dd", fg="#5b3a6e",
                        activebackground="#ff9ebb", activeforeground="#5b3a6e", bd=0, cursor="hand2",
                        command=lambda: quitToMenu())
quizQuitButton.place(relx=0.5, y=504, anchor=CENTER, width=130, height=30)
addHover(quizQuitButton, "#ffc8dd", "#ffb3d1")

# results page
Label(resultFrame, text="Quiz complete!", font=(FONT_HEAD, 20), bg="#fff8fc", fg="#5b3a6e").place(relx=0.5, y=34, anchor=CENTER)

rankBadge = Frame(resultFrame, bg="#9fe3cb")
rankBadge.place(relx=0.5, y=130, anchor=CENTER, width=130, height=130)
rankLabel = Label(rankBadge, text="", font=(FONT_DISPLAY, 50), bg="#9fe3cb", fg="#5b3a6e")
rankLabel.place(relx=0.5, rely=0.5, anchor=CENTER)

statValues = []
for number, caption in enumerate(("SCORE", "CORRECT", "TOTAL TIME")):
    card = makeCard(resultFrame, 40 + number * 150, 222, 140, 74)
    value = Label(card, text="", font=(FONT_DISPLAY, 16), bg="#FFFFFF", fg="#5b3a6e")
    value.place(relx=0.5, y=28, anchor=CENTER)
    Label(card, text=caption, font=(FONT_BODY, 8), bg="#FFFFFF", fg="#9b7ab3").place(relx=0.5, y=54, anchor=CENTER)
    statValues.append(value)

messageLabel = Label(resultFrame, text="", font=(FONT_SERIF, 13, "italic"), bg="#fff8fc", fg="#5b3a6e", wraplength=420)
messageLabel.place(relx=0.5, y=334, anchor=CENTER)
Label(resultFrame, text="Would you like to play again?", font=(FONT_HEAD, 12), bg="#fff8fc", fg="#5b3a6e").place(
    relx=0.5, y=384, anchor=CENTER)

playAgainButton = Button(resultFrame, text="Play Again", font=(FONT_HEAD, 12), bg="#9fe3cb", fg="#5b3a6e",
                         activebackground="#ff9ebb", activeforeground="#5b3a6e", bd=0, cursor="hand2",
                         command=lambda: displayMenu())
playAgainButton.place(relx=0.5, y=428, anchor=CENTER, width=200, height=40)
addHover(playAgainButton, "#9fe3cb", "#85d9bd")
quitButton = Button(resultFrame, text="Quit", font=(FONT_HEAD, 12), bg="#ff9ebb", fg="#5b3a6e",
                    activebackground="#ff9ebb", activeforeground="#5b3a6e", bd=0, cursor="hand2",
                    command=lambda: quitGame())
quitButton.place(relx=0.5, y=480, anchor=CENTER, width=200, height=40)
addHover(quitButton, "#ff9ebb", "#ff86a9")


# timer
def startTimer():
    """starting the countdown timer for the current question depending on the level."""
    global timeLeft, timerJob
    stopTimer()
    timeLeft = LEVELS[level][4] * 10  # counted in tenths of a second
    updateTimerDisplay()
    timerJob = root.after(100, tick)


def tick():
    """the countdown timer ticks down every 0.1 seconds, updating the display and checking for time up."""
    global timeLeft, timerJob
    if paused:
        timerJob = root.after(100, tick)
        return
    timeLeft -= 1
    updateTimerDisplay()
    if timeLeft <= 0:
        timerJob = None
        timeUp()
    else:
        timerJob = root.after(100, tick)


def stopTimer():
    """stopping the countdown timer if it is running"""
    global timerJob
    if timerJob is not None:
        root.after_cancel(timerJob)
        timerJob = None


def updateTimerDisplay():
    """updating the countdown timer bar and label, changing colour if time is running out."""
    limit = LEVELS[level][4] * 10
    fraction = timeLeft / limit
    if fraction > 0.5:
        barColour, textColour = "#9fe3cb", "#2f9e82"
    elif fraction > 0.25:
        barColour, textColour = "#ffc99a", "#e08a1e"
    else:
        barColour, textColour = "#ff9ebb", "#e0457b"
    style.configure("Timer.Horizontal.TProgressbar", background=barColour, lightcolor=barColour, darkcolor=barColour)
    timerBar["value"] = fraction * 100
    timeLabel.config(text=f"{(timeLeft + 9) // 10}s", fg=textColour)


def timeUp():
    """the user ran out of time for the current question."""
    correctAnswer = calculateAnswer(num1, num2, operation)
    feedbackLabel.config(text=f"Time's up!  The answer was {correctAnswer}.", fg="#e0457b")
    finishQuestion("miss", 1800)


# game
def displayMenu():
    """showing the difficulty level menu."""
    global gameInProgress, paused
    gameInProgress = False
    paused = False
    stopTimer()
    cancelNextQuestion()
    switchToFrame(menuFrame)


def startQuiz(chosenLevel):
    """reset the game state and starting a new quiz."""
    global level, score, questionNumber, totalSeconds, results, gameInProgress
    gameInProgress = True
    level = chosenLevel
    score = 0
    questionNumber = 0
    totalSeconds = 0.0
    results = []
    levelChip.config(text=LEVELS[level][0].upper(), bg=LEVELS[level][3])
    switchToFrame(quizFrame)
    nextQuestion()


def nextQuestion():
    """creating the next problem and displaying it after question 10."""
    global questionNumber, num1, num2, operation, attempt, nextJob
    nextJob = None
    questionNumber += 1
    if questionNumber > QUESTIONS_PER_GAME:
        displayResults()
        return
    num1 = randomInt(level)
    num2 = randomInt(level)
    operation = decideOperation()
    attempt = 1
    displayProblem()


def displayProblem():
    """showing the question then resetting the entry box and starting the countdown."""
    global locked
    questionLabel.config(text=f"Question {questionNumber} of {QUESTIONS_PER_GAME}")
    scoreLabel.config(text=f"Score {score}")
    problemLabel.config(text=f"{num1} {operation} {num2} =")
    feedbackLabel.config(text="")
    updatePips()
    answerEntry.config(state=NORMAL)
    answerEntry.delete(0, END)
    answerEntry.focus_set()
    submitButton.config(state=NORMAL)
    locked = False
    startTimer()


def updatePips():
    """colouring the progress bars according to the status of each question."""
    for number in range(QUESTIONS_PER_GAME):
        if number < len(results):
            status = results[number]
        elif number == questionNumber - 1:
            status = "current"
        else:
            status = "pending"
        pips[number].config(bg=PIP_COLOURS[status])


def submitAnswer(event=None):
    """reading the answer from the entry box and checking it whether it runs on button or enter key."""
    global score, attempt
    if locked:  # ignore clicks while feedback is showing
        return

    text = answerEntry.get().strip()
    digits = text
    if digits.startswith("-"):  # subtraction can give negative answers
        digits = digits[1:]
    if not digits.isdecimal():  # ensures the input contains valid digits before converting to int()
        feedbackLabel.config(text="Please type a whole number.", fg="#e08a1e")
        answerEntry.delete(0, END)
        return
    userAnswer = int(text)

    if isCorrect(userAnswer):
        if attempt == 1:
            score += POINTS_FIRST_TRY
            finishQuestion("full", 900)
        else:
            score += POINTS_SECOND_TRY
            finishQuestion("half", 900)
    elif attempt == 1:
        attempt = 2
        answerEntry.delete(0, END)
    else:
        finishQuestion("miss", 1800)


def isCorrect(userAnswer):
    """checking the answer then updating feedback."""
    correctAnswer = calculateAnswer(num1, num2, operation)

    if userAnswer == correctAnswer:
        if attempt == 1:
            feedbackLabel.config(text=f"Correct!  +{POINTS_FIRST_TRY} points", fg="#2f9e82")
        else:
            feedbackLabel.config(text=f"Correct on your second try!  +{POINTS_SECOND_TRY} points", fg="#2f9e82")
        return True

    if attempt == 1:
        feedbackLabel.config(text="Not quite - have one more go!", fg="#e08a1e")
    else:
        feedbackLabel.config(text=f"Wrong again. The answer was {correctAnswer}.", fg="#e0457b")
    return False


def finishQuestion(status, milliseconds):
    """end the current question while recording the result."""
    global locked, totalSeconds, nextJob
    stopTimer()
    totalSeconds += (LEVELS[level][4] * 10 - timeLeft) / 10
    results.append(status)
    updatePips()
    scoreLabel.config(text=f"Score {score}")
    locked = True
    submitButton.config(state=DISABLED)
    answerEntry.config(state=DISABLED)
    nextJob = root.after(milliseconds, nextQuestion)  # wait without freezing the window


def cancelNextQuestion():
    """cancelling the pending call to nextQuestion (used when the player leaves mid-feedback)."""
    global nextJob
    if nextJob is not None:
        root.after_cancel(nextJob)
        nextJob = None


def displayResults():
    """showing the final score, rank and a message based on how well the player did."""
    global gameInProgress
    gameInProgress = False
    rank = getRank(score)
    correctCount = results.count("full") + results.count("half")
    if rank in ("A+", "A", "B"):
        badgeColour = "#9fe3cb"
    elif rank in ("C", "D"):
        badgeColour = "#ffc99a"
    else:
        badgeColour = "#ff9ebb"
    rankBadge.config(bg=badgeColour)
    rankLabel.config(text=rank, bg=badgeColour)
    statValues[0].config(text=f"{score} / {MAX_SCORE}")
    statValues[1].config(text=f"{correctCount} / {QUESTIONS_PER_GAME}")
    statValues[2].config(text=formatTime(totalSeconds))

    if rank == "A+":
        message = "Outstanding - a maths superstar!"
    elif rank in ("A", "B"):
        message = "Great work - keep it up!"
    elif rank in ("C", "D"):
        message = "Good effort - practise to improve."
    else:
        message = "Don't give up - try an easier level and build up."
    messageLabel.config(text=message)
    switchToFrame(resultFrame)


def confirmQuit(message):
    """custom confirmation before quitting the app."""
    global quitChoice
    quitChoice = False
    box = Toplevel(root)
    box.title("Quit?")
    box.config(bg="#fff8fc")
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

    stayButton = Button(box, text="Keep playing", font=(FONT_HEAD, 11), bg="#b8ecd8", fg="#5b3a6e",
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
    """if the player pressed 'Yes, quit' in the confirmation box."""
    global quitChoice
    quitChoice = True
    box.destroy()


def quitToMenu():
    """Quit the current quiz but first ask the user then return to the home page."""
    global paused
    paused = True  # stops the timer when the quit box is open
    if confirmQuit("Are you sure you want to quit this level?\nYou will go back to the home page and "
                   "your progress in this game will be lost."):
        displayMenu()
    else:
        paused = False


def quitGame():
    """asking for the confirmation before closing the program."""
    global paused
    paused = True
    if gameInProgress:
        message = "Are you sure you want to quit the quiz?\nYour progress in this game will be lost."
    else:
        message = "Are you sure you want to quit the quiz?"
    if confirmQuit(message):
        stopTimer()
        root.destroy()
    else:
        paused = False


answerEntry.bind("<Return>", submitAnswer)

root.protocol("WM_DELETE_WINDOW", quitGame)

displayMenu()
root.mainloop()