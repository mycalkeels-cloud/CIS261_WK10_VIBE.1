import csv
import math
import os
import sys
from pathlib import Path


DATA_FILE = Path(__file__).with_name("student_grades.txt")
SCORE_COUNT = 3


def load_students():
    if not DATA_FILE.exists():
        return {}

    students = {}
    with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        expected_fields = ["student_id", "name", "score1", "score2", "score3"]
        if reader.fieldnames != expected_fields:
            raise ValueError("the file has an invalid or missing header")

        for line_number, row in enumerate(reader, start=2):
            student_id = row["student_id"].strip()
            name = row["name"].strip()
            try:
                scores = [float(row[f"score{index}"]) for index in range(1, 4)]
            except (TypeError, ValueError) as error:
                raise ValueError(f"invalid scores on line {line_number}") from error
            if (
                not student_id
                or not name
                or any(
                    not math.isfinite(score) or score < 0 or score > 100
                    for score in scores
                )
                or student_id in students
            ):
                raise ValueError(f"invalid or duplicate student record on line {line_number}")
            students[student_id] = {"name": name, "scores": scores}
    return students


def save_students(students):
    with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["student_id", "name", "score1", "score2", "score3"])
        for student_id in sorted(students):
            student = students[student_id]
            writer.writerow([student_id, student["name"], *student["scores"]])


def get_grade(scores):
    average = sum(scores) / SCORE_COUNT
    if average >= 90:
        letter = "A"
    elif average >= 80:
        letter = "B"
    elif average >= 70:
        letter = "C"
    elif average >= 60:
        letter = "D"
    else:
        letter = "F"
    return average, letter


def prompt_for_score(number):
    while True:
        raw_score = input(f"Test score {number} (0-100): ").strip()
        try:
            score = float(raw_score)
        except ValueError:
            print("Enter a number from 0 to 100.")
            continue
        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Enter a number from 0 to 100.")
            continue
        return score


def display_students(students):
    if not students:
        print("No student records found.")
        return

    headers = ("Student ID", "Name", "Score 1", "Score 2", "Score 3", "Average", "Grade")
    rows = []
    for student_id, student in sorted(
        students.items(), key=lambda item: (item[1]["name"].casefold(), item[0])
    ):
        average, grade = get_grade(student["scores"])
        rows.append(
            (
                student_id,
                student["name"],
                *(f"{score:.2f}" for score in student["scores"]),
                f"{average:.2f}",
                grade,
            )
        )

    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def search_students(students, search_name):
    query = search_name.strip().casefold()
    matches = {
        student_id: student
        for student_id, student in students.items()
        if query in student["name"].casefold()
    }
    if not matches:
        print("No matching students found.")
    else:
        display_students(matches)


def display_class_statistics(students):
    if not students:
        print("No student records available for class statistics.")
        return

    averages = [get_grade(student["scores"])[0] for student in students.values()]
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def read_menu_choice():
    prompt = "Choose A, D, S, C, or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip().casefold()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        original_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setcbreak(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, original_settings
            )
    print()
    return choice.casefold()


def main():
    try:
        students = load_students()
    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not load student records from {DATA_FILE}: {error}")
        return

    print(f"Loaded {len(students)} student record(s).")
    while True:
        print(
            "\nStudent Grade Records"
            "\nA. Add student"
            "\nD. Display all students"
            "\nS. Search students by name"
            "\nC. Display class statistics"
            "\nESC. Exit"
        )
        choice = read_menu_choice()

        if choice == "\x1b":
            print("Goodbye.")
            break
        if choice == "a":
            student_id = input("Student ID: ").strip()
            name = input("Student name: ").strip()
            if not student_id or not name:
                print("Student ID and name are required.")
                continue
            if student_id in students:
                print("That student ID already exists.")
                continue
            scores = [prompt_for_score(number) for number in range(1, SCORE_COUNT + 1)]
            students[student_id] = {"name": name, "scores": scores}
            try:
                save_students(students)
                print(f"Added {name} and saved the record.")
            except OSError as error:
                print(f"Could not save student records: {error}")
        elif choice == "d":
            display_students(students)
        elif choice == "s":
            search_students(students, input("Enter all or part of the student's name: "))
        elif choice == "c":
            display_class_statistics(students)
        else:
            print("Invalid choice. Select A, D, S, C, or press ESC.")


if __name__ == "__main__":
    main()
