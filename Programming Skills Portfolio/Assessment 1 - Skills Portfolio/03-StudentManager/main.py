"""Exercise 3 - Student Manager"""

from tkinter import *
from tkinter import messagebox
from tkinter import ttk
from datetime import datetime
import os

SCRIPT_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(SCRIPT_FOLDER, "..", "A1 - Resources", "studentMarks.txt")  # path to the marks file, built from this file's own folder

COURSEWORK_MAX = 20
COURSEWORK_COUNT = 3
EXAM_MAX = 100
TOTAL_AVAILABLE = COURSEWORK_MAX * COURSEWORK_COUNT + EXAM_MAX  # 20 x 3 + 100 = 160 marks in total
CODE_MIN = 1000
CODE_MAX = 9999


# Fonts
FONT_DISPLAY = "Segoe UI Black"
FONT_HEAD = "Segoe UI Semibold"
FONT_BODY = "Segoe UI"
FONT_SERIF = "Georgia"

quitChoice = False
students = []

def gradeFor(percentage):
    """return the letter grade for a percentage (A, B, C, D or F)."""
    if percentage >= 70:
        return "A"
    elif percentage >= 60:
        return "B"
    elif percentage >= 50:
        return "C"
    elif percentage >= 40:
        return "D"
    else:
        return "F"


def courseworkOf(student):
    """returns the total coursework marks (out of 60) for a student."""
    return sum(student["marks"])


def totalOf(student):
    """returns the total marks for a student."""
    return courseworkOf(student) + student["exam"]


def percentageOf(student):
    """overall percentage for a student (0-100)."""
    return totalOf(student) / TOTAL_AVAILABLE * 100


def loadStudents():
    """reads the student file and fills the students list with dictionaries."""
    global students
    students = []
    if not os.path.exists(DATA_FILE):
        messagebox.showerror("File not found", f"Could not find the marks file:\n{DATA_FILE}")
        return
    with open(DATA_FILE) as file_handler:
        lines = file_handler.readlines()

    for line in lines[1:]:
        line = line.strip()
        if line != "":
            parts = line.split(",")
            student = {
                "code": int(parts[0]),
                "name": parts[1].strip(),
                "marks": [int(parts[2]), int(parts[3]), int(parts[4])],
                "exam": int(parts[5]),
            }
            students.append(student)


def saveStudents():
    """writes the student data back to the file."""
    with open(DATA_FILE, "w") as file_handler:
        file_handler.write(f"{len(students)}\n")
        for s in students:
            marks = f"{s['marks'][0]},{s['marks'][1]},{s['marks'][2]}"
            file_handler.write(f"{s['code']},{s['name']},{marks},{s['exam']}\n")


def averagePercentage():
    """returns the average overall percentage for the whole class."""
    if len(students) == 0:
        return 0
    allPercentages = []
    for s in students:
        allPercentages.append(percentageOf(s))
    return sum(allPercentages) / len(allPercentages)


def findStudents(query):
    """returns a list of students whose name or code matches the query (case-insensitive)."""
    query = query.strip()
    if " - " in query:
        query = query.split(" - ")[0].strip()
    found = []
    if query == "":
        return found
    if query.isdecimal():
        for s in students:
            if s["code"] == int(query):
                found.append(s)
        return found
    lowered = query.lower()
    for s in students:
        if s["name"].lower() == lowered:
            found.append(s)
    if len(found) > 0:
        return found
    for s in students:
        if lowered in s["name"].lower():
            found.append(s)
    return found


def extremeStudents(wantHighest):
    """returns a list of students with the highest or lowest total marks."""
    result = []
    if len(students) == 0:
        return result
    best = totalOf(students[0])
    for s in students:
        if wantHighest and totalOf(s) > best:
            best = totalOf(s)
        elif not wantHighest and totalOf(s) < best:
            best = totalOf(s)
    for s in students:
        if totalOf(s) == best:
            result.append(s)
    return result


def sortedStudents(field, descending):
    """returns a list of students sorted by the chosen field and direction."""
    if field == "Name":
        return sorted(students, key=lambda s: s["name"].lower(), reverse=descending)  # the lambda tells sorted() what to sort by
    elif field == "Student number":
        return sorted(students, key=lambda s: s["code"], reverse=descending)
    elif field == "Total coursework":
        return sorted(students, key=lambda s: courseworkOf(s), reverse=descending)
    elif field == "Exam mark":
        return sorted(students, key=lambda s: s["exam"], reverse=descending)
    else:
        return sorted(students, key=lambda s: percentageOf(s), reverse=descending)


def validateStudent(codeText, name, markTexts, examText, ignoreCode=None):
    """checks the form fields and returns a student dictionary if valid or displays an error message if not."""
    name = name.strip()
    if name == "":
        return None, "Please enter the student's name."
    if "," in name:  # commas separate the fields in the file
        return None, "The name cannot contain a comma (commas separate the fields in the file)."

    codeText = codeText.strip()
    if not codeText.isdecimal():
        return None, "Student number must be a whole number."
    code = int(codeText)
    if code < CODE_MIN or code > CODE_MAX:
        return None, f"Student number must be between {CODE_MIN} and {CODE_MAX}."
    if code != ignoreCode:  # an edited student can keep their own number
        for s in students:
            if s["code"] == code:
                return None, f"Student number {code} is already in use."

    marks = []
    for number in range(len(markTexts)):
        text = markTexts[number].strip()
        if not text.isdecimal():
            return None, f"Coursework mark {number + 1} must be a whole number."
        if int(text) > COURSEWORK_MAX:
            return None, f"Coursework mark {number + 1} must be between 0 and {COURSEWORK_MAX}."
        marks.append(int(text))

    examText = examText.strip()
    if not examText.isdecimal():
        return None, "Exam mark must be a whole number."
    if int(examText) > EXAM_MAX:
        return None, f"Exam mark must be between 0 and {EXAM_MAX}."

    return {"code": code, "name": name, "marks": marks, "exam": int(examText)}, ""


# window setup
root = Tk()
root.title("Student Manager")
root.geometry("1060x660")
root.resizable(0, 0)
root.config(bg="#fff8fc")

# table style
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=30, font=(FONT_BODY, 10), background="#FFFFFF",
                fieldbackground="#FFFFFF", foreground="#5b3a6e", borderwidth=0)
style.configure("Treeview.Heading", font=(FONT_HEAD, 10), background="#d9c2f0",
                foreground="#5b3a6e", relief="flat", padding=8)
style.map("Treeview.Heading", background=[("active", "#cbb0ea")])
style.map("Treeview", background=[("selected", "#ff9ebb")], foreground=[("selected", "#5b3a6e")])

# Header
Frame(root, bg="#ffd6e7").place(x=0, y=0, width=1060, height=76)
badge = Frame(root, bg="#ff9ebb")
badge.place(x=24, y=16, width=46, height=46)
Label(badge, text="SM", font=(FONT_DISPLAY, 15), bg="#ff9ebb", fg="#FFFFFF").place(relx=0.5, rely=0.5, anchor=CENTER)
Label(root, text="Student Manager 🎓", font=(FONT_DISPLAY, 20), bg="#ffd6e7", fg="#5b3a6e").place(x=84, y=10)
Label(root, text="Class records, marks and grades", font=(FONT_SERIF, 10, "italic"), bg="#ffd6e7", fg="#9b7ab3").place(x=86, y=46)
today = datetime.now()
Label(root, text=f"{today:%A, %d %B %Y}", font=(FONT_BODY, 11), bg="#ffd6e7", fg="#5b3a6e").place(x=1036, y=28, anchor=E)
for number, colour in enumerate(("#b8ecd8", "#bde0fe", "#d9c2f0")):
    Frame(root, bg=colour).place(x=number * 354, y=76, width=354, height=6)

# Main layout
sidebar = Frame(root, bg="#f6e8ff")
sidebar.place(x=0, y=82, width=300, height=578)
content = Frame(root, bg="#fff8fc")
content.place(x=300, y=82, width=760, height=578)

tablePage = Frame(content, bg="#fff8fc")
formPage = Frame(content, bg="#fff8fc")
sortPage = Frame(content, bg="#fff8fc")
for page in (tablePage, formPage, sortPage):
    page.place(x=0, y=0, width=760, height=578)


def switchToFrame(frame):
    """bringing one page to the front of the content area."""
    frame.tkraise()


def makeCard(parent, x, y, width, height):
    """creating a card with a soft shadow behind it."""
    Frame(parent, bg="#efd9ee").place(x=x + 4, y=y + 5, width=width, height=height)
    card = Frame(parent, bg="#FFFFFF")
    card.place(x=x, y=y, width=width, height=height)
    return card


def addHover(button, normalColour, hoverColour):
    """highlighting the button when the mouse is over it."""
    button.bind("<Enter>", lambda event: button.config(bg=hoverColour))
    button.bind("<Leave>", lambda event: button.config(bg=normalColour))


def styledButton(parent, text, colour, hoverColour, command, anchor=CENTER, fontSize=11, textColour="#5b3a6e"):
    """creating a consistently styled button."""
    button = Button(parent, text=text, font=(FONT_HEAD, fontSize), bg=colour, fg=textColour,
                    activebackground="#ff9ebb", activeforeground="#5b3a6e", bd=0, cursor="hand2",
                    anchor=anchor, padx=16, command=command)
    addHover(button, colour, hoverColour)
    return button


def makeEntry(parent):
    """creating an entry field with a coloured border."""
    border = Frame(parent, bg="#efd9ee")
    entry = Entry(border, font=(FONT_BODY, 12), width=30, bd=0, bg="#FFFFFF", fg="#5b3a6e", insertbackground="#5b3a6e")
    entry.pack(padx=2, pady=2, ipady=4)
    entry.bind("<FocusIn>", lambda event: border.config(bg="#ff9ebb"))
    entry.bind("<FocusOut>", lambda event: border.config(bg="#efd9ee"))
    return border, entry


# Statistic cards
statValues = []
statCaptions = []
statTitles = ["STUDENTS", "CLASS AVERAGE", "HIGHEST TOTAL", "LOWEST TOTAL"]
statColours = ["#d9c2f0", "#b8ecd8", "#ffd3b0", "#ff9ebb"]
for number in range(4):
    card = makeCard(tablePage, 24 + number * 182, 18, 168, 84)
    Frame(card, bg=statColours[number]).place(x=0, y=0, width=5, height=84)
    Label(card, text=statTitles[number], font=(FONT_BODY, 8), bg="#FFFFFF", fg="#9b7ab3").place(x=18, y=8)
    value = Label(card, text="", font=(FONT_DISPLAY, 17), bg="#FFFFFF", fg="#5b3a6e")
    value.place(x=16, y=26)
    caption = Label(card, text="", font=(FONT_BODY, 9), bg="#FFFFFF", fg="#9b7ab3")
    caption.place(x=18, y=60)
    statValues.append(value)
    statCaptions.append(caption)

tableHeading = Label(tablePage, text="", font=(FONT_HEAD, 16), bg="#fff8fc", fg="#5b3a6e")
tableHeading.place(x=24, y=116)

tableCard = makeCard(tablePage, 24, 158, 712, 366)
treeFrame = Frame(tableCard, bg="#FFFFFF")
treeFrame.place(x=8, y=8, width=696, height=350)
columns = ("name", "code", "coursework", "exam", "percentage", "grade")
table = ttk.Treeview(treeFrame, columns=columns, show="headings")  # show="headings" hides the empty first column
headings = {"name": "Name", "code": "Student No.", "coursework": "Coursework /60",
            "exam": "Exam /100", "percentage": "Overall %", "grade": "Grade"}
widths = {"name": 170, "code": 110, "coursework": 140, "exam": 100, "percentage": 110, "grade": 66}
for column in columns:
    table.heading(column, text=headings[column])
    if column == "name":
        table.column(column, width=widths[column], anchor=W)
    else:
        table.column(column, width=widths[column], anchor=CENTER)
scrollbar = Scrollbar(treeFrame, orient="vertical", command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
table.pack(side=LEFT, fill=BOTH, expand=YES)
scrollbar.pack(side=RIGHT, fill=Y)
table.tag_configure("odd", background="#fff3f9")
table.tag_configure("fail", foreground="#e0457b")

summaryLabel = Label(tablePage, text="", font=(FONT_BODY, 10), bg="#fff8fc", fg="#9b7ab3", anchor=W)
summaryLabel.place(x=26, y=538)


def updateStats():
    """updating the statistic cards of the current student list."""
    statValues[0].config(text=str(len(students)))
    statCaptions[0].config(text="in the class")
    statValues[1].config(text=f"{averagePercentage():.1f}%")
    statCaptions[1].config(text="overall percentage")
    top = extremeStudents(True)
    bottom = extremeStudents(False)
    if len(top) > 0:
        statValues[2].config(text=f"{totalOf(top[0])}/{TOTAL_AVAILABLE}")
        statCaptions[2].config(text=top[0]["name"])
    else:
        statValues[2].config(text="-")
        statCaptions[2].config(text="")
    if len(bottom) > 0:
        statValues[3].config(text=f"{totalOf(bottom[0])}/{TOTAL_AVAILABLE}")
        statCaptions[3].config(text=bottom[0]["name"])
    else:
        statValues[3].config(text="-")
        statCaptions[3].config(text="")


def showStudents(studentList, heading, summary=""):
    """showing a list of students in the table."""
    tableHeading.config(text=heading)
    table.delete(*table.get_children())  # clear the old rows first
    rowNumber = 0
    for s in studentList:
        tags = []
        if rowNumber % 2 == 1:
            tags.append("odd")
        if gradeFor(percentageOf(s)) == "F":
            tags.append("fail")
        table.insert("", END, tags=tags, values=(
            s["name"], s["code"], courseworkOf(s), s["exam"],
            f"{percentageOf(s):.1f}%", gradeFor(percentageOf(s))))
        rowNumber += 1
    updateStats()
    summaryLabel.config(text=summary)
    switchToFrame(tablePage)


def classSummary():
    """returning a summary of the current class size and average percentage."""
    return (f"Number of students in the class: {len(students)}        "
            f"Average percentage: {averagePercentage():.1f}%")


formMode = "add"
editingStudent = None

formHeading = Label(formPage, text="", font=(FONT_HEAD, 16), bg="#fff8fc", fg="#5b3a6e")
formHeading.place(x=24, y=22)

formCard = makeCard(formPage, 24, 68, 712, 340)
formLabels = ["Student number (1000-9999)", "Name",
              "Coursework mark 1 (0-20)", "Coursework mark 2 (0-20)",
              "Coursework mark 3 (0-20)", "Exam mark (0-100)"]
formEntries = []
for row in range(len(formLabels)):
    Label(formCard, text=formLabels[row], font=(FONT_BODY, 11), bg="#FFFFFF", fg="#5b3a6e").grid(
        row=row, column=0, sticky=W, padx=(28, 16), pady=9)
    border, entry = makeEntry(formCard)
    border.grid(row=row, column=1, sticky=W, pady=9)
    formEntries.append(entry)

formError = Label(formPage, text="", font=(FONT_HEAD, 11), bg="#fff8fc", fg="#e0457b", wraplength=680, anchor=W, justify=LEFT)
formError.place(x=26, y=424)


def openForm(mode, student=None):
    """showing the form for adding or updating a student."""
    global formMode, editingStudent
    formMode = mode
    editingStudent = student
    formError.config(text="")
    for entry in formEntries:
        entry.delete(0, END)
    if mode == "update":
        formHeading.config(text=f"Update record - {student['name']}")
        values = [student["code"], student["name"], student["marks"][0],
                  student["marks"][1], student["marks"][2], student["exam"]]
        for number in range(len(values)):
            formEntries[number].insert(0, str(values[number]))
    else:
        formHeading.config(text="Add a new student")
    switchToFrame(formPage)
    formEntries[0].focus_set()


def saveForm():
    """validating the form then adding or updating the student in the list and saving to the file."""
    global editingStudent
    texts = []
    for entry in formEntries:
        texts.append(entry.get())
    ignore = None
    if formMode == "update":
        ignore = editingStudent["code"]
    student, error = validateStudent(texts[0], texts[1], texts[2:5], texts[5], ignore)
    if error != "":
        formError.config(text=error)
        messagebox.showerror("Invalid input", error)
        return

    if formMode == "add":
        students.append(student)
        saveStudents()
        refreshSelector()
        viewAll()
        messagebox.showinfo("Student added", f"{student['name']} has been added and saved to the file.")
    else:
        position = students.index(editingStudent)
        students[position] = student
        saveStudents()
        selector.set("")
        refreshSelector()
        showStudents([student], f"Updated record - {student['name']}", "Changes saved to the file.")
    editingStudent = None


formButtons = Frame(formPage, bg="#fff8fc")
formButtons.place(x=24, y=474)
styledButton(formButtons, "Save", "#b8ecd8", "#9fe0c8", lambda: saveForm()).pack(side=LEFT, padx=(0, 12), ipady=5, ipadx=18)
styledButton(formButtons, "Cancel", "#d9c2f0", "#c7a9e8", lambda: viewAll()).pack(side=LEFT, ipady=5, ipadx=18)

Label(sortPage, text="Sort student records", font=(FONT_HEAD, 16), bg="#fff8fc", fg="#5b3a6e").place(x=24, y=22)
sortCard = makeCard(sortPage, 24, 68, 712, 300)

sortField = StringVar(value="Name")
sortOrder = StringVar(value="ascending")

Label(sortCard, text="SORT BY", font=(FONT_HEAD, 9), bg="#FFFFFF", fg="#b07fd8").place(x=28, y=20)
fieldNames = ["Name", "Student number", "Total coursework", "Exam mark", "Overall percentage"]
for number in range(len(fieldNames)):
    Radiobutton(sortCard, text=fieldNames[number], variable=sortField, value=fieldNames[number],
                font=(FONT_BODY, 12), bg="#FFFFFF", fg="#5b3a6e", activebackground="#FFFFFF", selectcolor="#FFFFFF",
                highlightthickness=0).place(x=40, y=54 + number * 42)

Label(sortCard, text="ORDER", font=(FONT_HEAD, 9), bg="#FFFFFF", fg="#b07fd8").place(x=380, y=20)
Radiobutton(sortCard, text="Ascending (A-Z, low to high)", variable=sortOrder, value="ascending",
            font=(FONT_BODY, 12), bg="#FFFFFF", fg="#5b3a6e", activebackground="#FFFFFF", selectcolor="#FFFFFF",
            highlightthickness=0).place(x=392, y=54)
Radiobutton(sortCard, text="Descending (Z-A, high to low)", variable=sortOrder, value="descending",
            font=(FONT_BODY, 12), bg="#FFFFFF", fg="#5b3a6e", activebackground="#FFFFFF", selectcolor="#FFFFFF",
            highlightthickness=0).place(x=392, y=96)


def applySort():
    """displaying students in the selected order."""
    descending = sortOrder.get() == "descending"
    field = sortField.get()
    showStudents(sortedStudents(field, descending), f"Sorted by {field} ({sortOrder.get()})", classSummary())


sortButtons = Frame(sortPage, bg="#fff8fc")
sortButtons.place(x=24, y=396)
styledButton(sortButtons, "Sort", "#b8ecd8", "#9fe0c8", lambda: applySort()).pack(side=LEFT, padx=(0, 12), ipady=5, ipadx=18)
styledButton(sortButtons, "Cancel", "#d9c2f0", "#c7a9e8", lambda: viewAll()).pack(side=LEFT, ipady=5, ipadx=18)


# menu option functions
def refreshSelector():
    """updating the selector with the current list of students."""
    choices = []
    for s in students:
        choices.append(f"{s['code']} - {s['name']}")
    selector["values"] = choices


def getSelectedStudent():
    """selecting a student from the dropdown"""
    text = selector.get().strip()
    if text == "":
        messagebox.showinfo("Select a student", "Please pick a student from the list, or type a student number or name.")
        return None
    matches = findStudents(text)
    if len(matches) == 0:
        messagebox.showerror("Not found", f"No student matches '{text}'.")
        return None
    if len(matches) > 1:
        names = ""
        for s in matches:
            names = names + f"{s['code']} - {s['name']}\n"
        messagebox.showinfo("Several matches", f"More than one student matches. Please be more specific:\n\n{names}")
        return None
    return matches[0]


def viewAll():
    """Option 1: display the list of students in a table"""
    showStudents(students, "All student records", classSummary())


def viewIndividual():
    """Option 2: displaying the selected student"""
    student = getSelectedStudent()
    if student is not None:
        showStudents([student], f"Record for {student['name']}", "Showing 1 student.")


def showHighest():
    """Option 3: displaying the students who got the highest marks."""
    top = extremeStudents(True)
    if top:
        showStudents(top, "Highest overall mark", f"Total score: {totalOf(top[0])} out of {TOTAL_AVAILABLE}")


def showLowest():
    """Option 4: displaying the students who got the lowest marks."""
    bottom = extremeStudents(False)
    if bottom:
        showStudents(bottom, "Lowest overall mark", f"Total score: {totalOf(bottom[0])} out of {TOTAL_AVAILABLE}")

def sortRecords():
    """Option 5: show the sort page."""
    switchToFrame(sortPage)


def addStudent():
    """Option 6: adding a new student"""
    openForm("add")

def deleteStudent():
    """Option 7: deleting the selected student's record"""
    student = getSelectedStudent()
    if student is None:
        return
    answer = messagebox.askyesno("Delete student", f"Delete {student['name']} ({student['code']})?\nThis cannot be undone.")
    if answer:
        students.remove(student)
        saveStudents()
        selector.set("")
        refreshSelector()
        viewAll()

def updateStudent():
    """Option 8: open the form to update the selected student."""
    student = getSelectedStudent()
    if student is not None:
        openForm("update", student)

# menu panel
Label(sidebar, text="MENU", font=(FONT_HEAD, 10), bg="#f6e8ff", fg="#a88bc2").pack(anchor=W, padx=24, pady=(16, 6))
menuItems = [
    ("1   View all student records", viewAll),
    ("2   View individual student record", viewIndividual),
    ("3   Show highest total score", showHighest),
    ("4   Show lowest total score", showLowest),
    ("5   Sort student records", sortRecords),
    ("6   Add a student record", addStudent),
    ("7   Delete a student record", deleteStudent),
    ("8   Update a student record", updateStudent),
]

styledButton(sidebar, "Quit", "#ff9ebb", "#ff86a9", lambda: quitApp(), fontSize=10).pack(side=BOTTOM, fill=X, padx=24, pady=16, ipady=3)

for text, action in menuItems:
    styledButton(sidebar, text, "#FFFFFF", "#ffd0e3", action, anchor=W, fontSize=10).pack(fill=X, padx=24, pady=2, ipady=3)

Label(sidebar, text="SELECT A STUDENT", font=(FONT_HEAD, 9), bg="#f6e8ff", fg="#a88bc2").pack(anchor=W, padx=24, pady=(14, 0))
Label(sidebar, text="for options 2, 7 and 8 - pick from the list\nor type a student number or name", font=(FONT_BODY, 8),
      bg="#f6e8ff", fg="#a88bc2", justify=LEFT).pack(anchor=W, padx=24, pady=(2, 0))
selector = ttk.Combobox(sidebar, font=(FONT_BODY, 11))
selector.pack(fill=X, padx=24, pady=6)

def confirmQuit(message):
    """custom confirmation before quitting the app."""
    global quitChoice
    quitChoice = False
    box = Toplevel(root)
    box.title("Quit?")
    box.config(bg="#fff8fc")
    box.resizable(0, 0)
    width = 430
    height = 230
    left = root.winfo_x() + (root.winfo_width() - width) // 2
    top = root.winfo_y() + (root.winfo_height() - height) // 2
    box.geometry(f"{width}x{height}+{left}+{top}")
    box.transient(root)
    box.grab_set()

    for number, colour in enumerate(("#b8ecd8", "#bde0fe", "#d9c2f0")):
        Frame(box, bg=colour).place(x=number * 144, y=0, width=144, height=8)
    Label(box, text="Leaving so soon? 💕", font=(FONT_HEAD, 17), bg="#fff8fc", fg="#5b3a6e").place(relx=0.5, y=52, anchor=CENTER)
    Label(box, text=message, font=(FONT_BODY, 11), bg="#fff8fc", fg="#9b7ab3", wraplength=370,
          justify=CENTER).place(relx=0.5, y=112, anchor=CENTER)

    stayButton = Button(box, text="Stay", font=(FONT_HEAD, 11), bg="#b8ecd8", fg="#5b3a6e",
                            activebackground="#9fe0c8", bd=0, cursor="hand2", command=box.destroy)
    stayButton.place(x=42, y=164, width=160, height=40)
    yesButton = Button(box, text="Yes, quit", font=(FONT_HEAD, 11), bg="#ff9ebb", fg="#5b3a6e",
                           activebackground="#ff86a9", bd=0, cursor="hand2", command=lambda: chooseQuit(box))
    yesButton.place(x=228, y=164, width=160, height=40)
    addHover(stayButton, "#b8ecd8", "#9fe0c8")
    addHover(yesButton, "#ff9ebb", "#ff86a9")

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
    if confirmQuit("Are you sure you want to quit?\nAny changes you made are already saved to the file."):
        root.destroy()

root.protocol("WM_DELETE_WINDOW", quitApp)

loadStudents()
refreshSelector()
viewAll()
root.mainloop()