import sys
import random
import sqlite3
import datetime
import time
import locale

from PyQt5 import QtCore, QtGui
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QLineEdit, QTableWidgetItem, QInputDialog,
                             QColorDialog)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt
from history import History_Ui
from letter4 import Letter4_Ui
from letter5 import Letter5_Ui
from letter6 import Letter6_Ui
from main_ui import Ui_MainWindow
from result import Result_Ui
from rules import Rules_Ui
from settings import Settings_Ui
from statistics import Statistics_Ui
from entrance import Entrance_Ui
from login import Login_Ui
from registration import Registration_Ui

locale.setlocale(locale.LC_TIME, 'ru')


class Entrance(QWidget, Entrance_Ui):
    def __init__(self):
        super(Entrance, self).__init__()
        self.setupUi(self)
        self.click_btn()

    def click_btn(self):
        self.entranceBtn.clicked.connect(self.open_login)
        self.registrationBtn.clicked.connect(self.open_registration)

    def open_login(self):
        self.login = Login()
        self.close()
        self.login.show()

    def open_registration(self):
        self.registration = Registration()
        self.close()
        self.registration.show()


class Login(QWidget, Login_Ui):
    def __init__(self):
        super(Login, self).__init__()
        self.setupUi(self)
        self.entranceBtn.clicked.connect(self.login)

    def login(self):
        self.nickname = None
        with sqlite3.connect('wordly_db') as con:
            if self.loginEdit.text() == '' or self.passwordEdit.text() == '':
                self.messageLabel.setText('Введите логин и пароль!')
            else:
                check = con.cursor().execute("""SELECT password FROM user
                                            WHERE nickname = ?""", (self.loginEdit.text(), )).fetchone()
                if check is not None:
                    if self.passwordEdit.text() == check[0]:
                        self.nickname = self.loginEdit.text()
                        self.main = Main(self.nickname)
                        self.close()
                        self.main.show()
                if not self.nickname:
                    self.messageLabel.setText('Неверный логин или пароль')


class Registration(QWidget, Registration_Ui):
    def __init__(self):
        super(Registration, self).__init__()
        self.setupUi(self)
        self.createBtn.clicked.connect(self.create_account)

    def create_account(self):
        flag = False
        if self.loginEdit.text() == '' or self.passwordEdit_1.text() == '':
            self.messageLabel.setText('Введите логин и пароль!')
        else:
            with sqlite3.connect('wordly_db') as con:
                check = con.cursor().execute("""SELECT id FROM user
                 WHERE nickname = ?""", (self.loginEdit.text(), )).fetchone()
                if check is not None:
                    self.messageLabel.setText('Имя пользователя уже занято.')
                elif self.passwordEdit_1.text() != self.passwordEdit_2.text():
                    self.messageLabel.setText('Пароли не совпадают.')
                else:
                    self.nickname = self.loginEdit.text()
                    self.password = self.passwordEdit_1.text()
                    con.cursor().execute("""INSERT INTO user
                                        (nickname, password)
                                        VALUES (?, ?);""", (self.nickname, self.password))
                    con.commit()
                    flag = True
        if flag:
            self.add_statistics()
            self.start()

    def add_statistics(self):
        with sqlite3.connect('wordly_db') as con:
            con.cursor().execute("""INSERT INTO statistics 
                                    (user_id, points, games, games_won, streak_of_victories, max_streak,
                                    average_attempts, hints, win_percentage, attempts)
                                    VALUES ((SELECT id FROM user 
                                    WHERE nickname = ?), 0, 0, 0, 0, 0, 0.0, 0, 0, 0)""", (self.nickname, ))
            con.commit()

    def start(self):
        self.main = Main(self.nickname)
        self.close()
        self.main.show()


class Main(QMainWindow, Ui_MainWindow):
    def __init__(self, nickname):
        super(Main, self).__init__()
        self.nickname = nickname
        self.setupUi(self)
        self.click_btn()

    def click_btn(self):
        self.rulesBtn.clicked.connect(self.open_rules)
        self.statisticsBtn.clicked.connect(self.open_stat)
        self.historyBtn.clicked.connect(self.open_history)
        self.settingsBtn.clicked.connect(self.open_settings)
        self.fourLettersBtn.clicked.connect(self.open_letter4)
        self.fiveLettersBtn.clicked.connect(self.open_letter5)
        self.sixLettersBtn.clicked.connect(self.open_letter6)
        self.timeBtn.clicked.connect(self.open_time_mode)
        self.friendBtn.clicked.connect(self.open_friend_mode)

    def open_rules(self):
        self.rules = Rules(self.nickname)
        self.close()
        self.rules.show()

    def open_stat(self):
        self.stat = Statistics(self.nickname)
        self.close()
        self.stat.show()

    def open_history(self):
        self.history = History(self.nickname)
        self.close()
        self.history.show()

    def open_settings(self):
        self.settings = Settings(self.nickname)
        self.close()
        self.settings.show()

    def open_letter4(self):
        self.letter4 = Letter4(self.nickname)
        self.close()
        self.letter4.show()

    def open_letter5(self):
        self.letter5 = Letter5(self.nickname)
        self.close()
        self.letter5.show()

    def open_letter6(self):
        self.letter6 = Letter6(self.nickname)
        self.close()
        self.letter6.show()

    def open_time_mode(self):
        self.time_mode = TimeMode(self.nickname)
        self.close()
        self.time_mode.show()

    def open_friend_mode(self):
        symbol_error = False
        len_error = False
        while True:
            if symbol_error:
                word, ok_pressed = QInputDialog.getText(
                    self, "Слово другу", "Только буквы русского алфавита (кроме ё)!")
            elif len_error:
                word, ok_pressed = QInputDialog.getText(
                    self, "Слово другу", "5 букв!!!!!!!!!!!!!!!!!!")
            else:
                word, ok_pressed = QInputDialog.getText(
                    self, "Слово другу", "Введите слово из 5 букв.")
            if ok_pressed:
                if not all(1040 <= ord(i) <= 1103 for i in word):
                    symbol_error = True
                    len_error = False
                elif len(word) != 5:
                    len_error = True
                    symbol_error = False
                else:
                    self.friend_mode = FriendWord(self.nickname, word)
                    self.close()
                    self.friend_mode.show()
                    break
            else:
                break


class BaseWidget(QWidget):
    def open_rules(self):
        self.rules = Rules(self.nickname)
        self.close()
        self.rules.show()

    def open_main(self):
        self.main = Main(self.nickname)
        self.close()
        self.main.show()

    def open_stat(self):
        self.stat = Statistics(self.nickname)
        self.close()
        self.stat.show()

    def open_history(self):
        self.history = History(self.nickname)
        self.close()
        self.history.show()

    def open_settings(self):
        self.settings = Settings(self.nickname)
        self.close()
        self.settings.show()


class Rules(BaseWidget, Rules_Ui):
    def __init__(self, nickname):
        super(Rules, self).__init__()
        self.nickname = nickname
        self.setupUi(self)
        self.textEdit.setReadOnly(True)
        self.click_btn()

    def click_btn(self):
        self.mainBtn.clicked.connect(self.open_main)
        self.statisticsBtn.clicked.connect(self.open_stat)
        self.historyBtn.clicked.connect(self.open_history)
        self.settingsBtn.clicked.connect(self.open_settings)


class Statistics(BaseWidget, Statistics_Ui):
    def __init__(self, nickname):
        super(Statistics, self).__init__()
        self.nickname = nickname
        self.setupUi(self)
        self.set_statistics()
        self.click_btn()

    def click_btn(self):
        self.mainBtn.clicked.connect(self.open_main)
        self.rulesBtn.clicked.connect(self.open_rules)
        self.historyBtn.clicked.connect(self.open_history)
        self.settingsBtn.clicked.connect(self.open_settings)

    def set_statistics(self):
        with sqlite3.connect('wordly_db') as con:
            stats = con.cursor().execute("""SELECT points, games, games_won, streak_of_victories, max_streak,
                                    average_attempts, hints, win_percentage FROM statistics
                                    WHERE user_id = (SELECT id FROM user 
                                    WHERE nickname = ?)""", (self.nickname, )).fetchone()
            self.pointsLabel.setText(f'Очки:\n{stats[0]}')
            self.gamesLabel.setText(f'Игр сыграно:\n{stats[1]}')
            self.games_wonLabel.setText(f'Всего побед:\n{stats[2]}')
            self.streak_of_victoriesLabel.setText(f'Длина текущей череды побед:\n{stats[3]}')
            self.max_streakLabel.setText(f'Максимальная череда побед:\n{stats[4]}')
            self.average_attemptsLabel.setText(f'Среднее количество попыток на отгаданное слово:\n{stats[5]}')
            self.hintsLabel.setText(f'Использовано подсказок:\n{stats[6]}')
            self.win_percentageLabel.setText(f'Процент побед:\n{stats[7]}%')


class History(BaseWidget, History_Ui):
    def __init__(self, nickname):
        super(History, self).__init__()
        self.nickname = nickname
        self.setupUi(self)
        self.set_history()
        self.click_btn()

    def click_btn(self):
        self.mainBtn.clicked.connect(self.open_main)
        self.rulesBtn.clicked.connect(self.open_rules)
        self.statisticsBtn.clicked.connect(self.open_stat)
        self.settingsBtn.clicked.connect(self.open_settings)

    def set_history(self):
        with sqlite3.connect('wordly_db') as con:
            history = con.cursor().execute("""SELECT datetime, word, result FROM history
                                            WHERE user_id = (SELECT id FROM user 
                                            WHERE nickname = ?)""", (self.nickname, )).fetchall()
            if len(history) == 0:
                self.history_table.setColumnCount(1)
                self.history_table.setHorizontalHeaderLabels(['Здесь будет история ваших игр.'])
                self.history_table.resizeColumnsToContents()
            else:
                self.history_table.setColumnCount(3)
                self.history_table.setRowCount(len(history))
                self.history_table.setHorizontalHeaderLabels(['                  дата/время                  ',
                                                              ' слово ', '  результат  '])
                self.history_table.resizeColumnsToContents()
                for i in range(len(history)):
                    for j in range(3):
                        item = QTableWidgetItem(history[i][j])
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        self.history_table.setItem(i, j, item)
                        if history[i][j] == 'победа':
                            self.history_table.item(i, j).setBackground(QColor(0, 127, 0))
                            self.history_table.item(i, j - 1).setBackground(QColor(0, 127, 0))
                            self.history_table.item(i, j - 2).setBackground(QColor(0, 127, 0))
                        elif history[i][j] == 'поражение':
                            self.history_table.item(i, j).setBackground(QColor(255, 0, 0))
                            self.history_table.item(i, j - 1).setBackground(QColor(255, 0, 0))
                            self.history_table.item(i, j - 2).setBackground(QColor(255, 0, 0))


class Settings(BaseWidget, Settings_Ui):
    def __init__(self, nickname):
        super(Settings, self).__init__()
        self.nickname = nickname
        self.setupUi(self)
        self.label_2.setText(f'Текущий пользователь: {self.nickname}')
        self.selected_color()
        self.click_btn()

    def selected_color(self):
        with sqlite3.connect('wordly_db') as con:
            colors = con.cursor().execute("""SELECT color FROM user 
                                                    WHERE nickname = ?""", (self.nickname, )).fetchone()[0]
        if colors == '0, 128, 0, 218, 165, 32':
            self.radioButton.setChecked(True)
        elif colors == '255, 0, 0, 0, 0, 255':
            self.radioButton_2.setChecked(True)
        elif colors == '255, 192, 203, 0, 191, 255':
            self.radioButton_3.setChecked(True)
        else:
            self.radioButton_4.setChecked(True)

    def click_btn(self):
        self.mainBtn.clicked.connect(self.open_main)
        self.rulesBtn.clicked.connect(self.open_rules)
        self.statisticsBtn.clicked.connect(self.open_stat)
        self.historyBtn.clicked.connect(self.open_history)
        self.change_accountBtn.clicked.connect(self.change_account)
        self.radioButton.clicked.connect(self.set_color1)
        self.radioButton_2.clicked.connect(self.set_color2)
        self.radioButton_3.clicked.connect(self.set_color3)
        self.radioButton_4.clicked.connect(self.custom_color)

    def change_account(self):
        self.entrance = Entrance()
        self.close()
        self.entrance.show()

    def set_color1(self):
        with sqlite3.connect('wordly_db') as con:
            con.cursor().execute("""UPDATE user SET color = '0, 128, 0, 218, 165, 32' 
                                WHERE nickname = ?""", (self.nickname, ))
            con.commit()

    def set_color2(self):
        with sqlite3.connect('wordly_db') as con:
            con.cursor().execute("""UPDATE user SET color = '255, 0, 0, 0, 0, 255' 
                                WHERE nickname = ?""", (self.nickname, ))
            con.commit()

    def set_color3(self):
        with sqlite3.connect('wordly_db') as con:
            con.cursor().execute("""UPDATE user SET color = '255, 192, 203, 0, 191, 255' 
                                WHERE nickname = ?""", (self.nickname, ))
            con.commit()

    def custom_color(self):
        c1 = QColorDialog.getColor()
        if c1.isValid():
            c2 = QColorDialog.getColor()
            if c2.isValid():
                c1 = self.hex_to_rgb(c1.name())
                c2 = self.hex_to_rgb(c2.name())
                c3 = c1 + c2
                with sqlite3.connect('wordly_db') as con:
                    con.cursor().execute("""UPDATE user SET color = ? WHERE nickname = ?""",
                                         (', '.join(c3),
                                          self.nickname))
                    con.commit()

    def hex_to_rgb(self, hex):
        h = hex.lstrip('#')
        return tuple(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


class BaseMode(QWidget):
    def create_fields(self, n, lst):
        for row in range(6):
            for col in range(n // 6):
                self.lineEdit = QLineEdit(self)
                self.lineEdit.setStyleSheet('''background-color: rgba(255, 255, 255, 30);
                                            border: 1px solid rgba(255, 255, 255, 40);
                                            font-size: 25pt;
                                            border-radius: 7px;
                                            color: white;
                                            font-weight: bold;''')
                self.lineEdit.setMinimumSize(80, 80)
                self.lineEdit.setMaximumSize(80, 80)
                self.lineEdit.setAlignment(QtCore.Qt.AlignCenter)
                self.lineEdit.setMaxLength(1)
                if row != 0:
                    self.lineEdit.setReadOnly(True)
                lst.append(self.lineEdit)
                self.gridLayout.addWidget(self.lineEdit, row, col)

    def check(self):
        self.message.setText('')
        self.line_edits_filled = []
        letters = []
        counter = 0
        self.get_colors()
        for i in range(self.n * 6):
            if len(self.line_edits[i].text()) > 0:
                self.line_edits_filled.append(self.line_edits[i])
                letters.append(self.line_edits[i].text())
            else:
                break

        if not len(self.line_edits_filled) % self.n:
            if ''.join(letters[-self.n:]).capitalize() in self.words or self.friend:
                for i in range(len(self.line_edits_filled[-self.n:])):
                    if self.line_edits_filled[-self.n:][i].text().lower() == list(self.hidden_word)[i].lower():
                        self.line_edits_filled[-self.n:][i].setStyleSheet(f'''background-color: 
                                                    rgb({self.colors[0]}, {self.colors[1]}, {self.colors[2]});
                                                    border: 1px solid rgb(0, 0, 0);
                                                    font-size: 25pt;
                                                    border-radius: 7px;
                                                    color: white;
                                                    font-weight: bold;''')
                        self.line_edits_filled[-self.n:][i].setReadOnly(True)
                        counter += 1

                    elif self.line_edits_filled[-self.n:][i].text().lower() in list(self.hidden_word.lower()):
                        self.line_edits_filled[-self.n:][i].setStyleSheet(f'''background-color: 
                                                    rgb({self.colors[3]}, {self.colors[4]}, {self.colors[5]});
                                                    border: 1px solid rgb(0, 0, 0);
                                                    font-size: 25pt;
                                                    border-radius: 7px;
                                                    color: white;
                                                    font-weight: bold;''')
                        self.line_edits_filled[-self.n:][i].setReadOnly(True)

                    else:
                        self.line_edits_filled[-self.n:][i].setStyleSheet('''background-color: rgb(105, 105, 105);
                                                    border: 1px solid rgb(0, 0, 0);
                                                    font-size: 25pt;
                                                    border-radius: 7px;
                                                    color: white;
                                                    font-weight: bold;''')
                        self.line_edits_filled[-self.n:][i].setReadOnly(True)
                self.attempts += 1
                if counter == self.n:
                    if self.time:
                        final_time = round(self.t.stop())
                        self.res = ResWindow(self.nickname, self.hidden_word, self.n, self.attempts, victory=True,
                                             final_time=final_time)
                    else:
                        if not self.friend:
                            self.res = ResWindow(self.nickname, self.hidden_word, self.n, self.attempts, victory=True)
                        else:
                            self.res = ResWindow(self.nickname, self.hidden_word, self.n, self.attempts, victory=True,
                                                 friend=self.friend)
                    self.close()
                    self.res.show()
                else:
                    try:
                        for i in range(len(self.line_edits_filled), len(self.line_edits_filled) + self.n):
                            self.line_edits[i].setReadOnly(False)
                    except IndexError:
                        if self.time:
                            final_time = round(self.t.stop())
                            self.res = ResWindow(self.nickname, self.hidden_word, self.n, self.attempts,
                                                 final_time=final_time)
                        else:
                            if not self.friend:
                                self.res = ResWindow(self.nickname, self.hidden_word, self.n, self.attempts)
                            else:
                                self.res = ResWindow(self.nickname, self.hidden_word, self.n, self.attempts,
                                                     friend=self.friend)
                        self.close()
                        self.res.show()
            else:
                self.message.setText(
                    f'Такого слова нет в словаре игры :(\nПопробуйте слово {random.choice(self.words)}.')
                self.line_edits_filled = self.line_edits_filled[:-self.n]
        else:
            self.message.setText('В слове не хватает букв!')

    def get_colors(self):
        with sqlite3.connect('wordly_db') as con:
            colors = con.cursor().execute("""SELECT color FROM user WHERE nickname = ?""",
                                          (self.nickname, )).fetchone()
            self.colors = colors[0].split(', ')

    def keyPressEvent(self, evt: QtGui.QKeyEvent) -> None:
        if evt.key() == Qt.Key_Space:
            self.check()

    def click_btn(self):
        self.backButton.clicked.connect(self.back)
        self.hintButton.clicked.connect(self.hint)
        self.checkBtn.clicked.connect(self.check)

    def back(self):
        self.main = Main(self.nickname)
        self.close()
        self.main.show()

    def hint(self):
        with sqlite3.connect('wordly_db') as con:
            points = con.cursor().execute("""SELECT points FROM statistics 
                                WHERE user_id = (SELECT id FROM user 
                                WHERE nickname = ?)""", (self.nickname, )).fetchone()[0]
        letter, ok_pressed = QInputDialog.getInt(
            self, "Подсказка", f"Какую букву открыть? Это будет стоить 10 очков (очков в наличии: {points}).",
            1, 1, self.n, 1)
        if ok_pressed:
            self.line_edits[len(self.line_edits_filled) + letter - 1].setText(list(self.hidden_word)[letter - 1])
            with sqlite3.connect('wordly_db') as con:
                con.cursor().execute("""UPDATE statistics SET points = points - 10, hints = hints + 1 
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""", (self.nickname, ))
                con.commit()


class Letter4(BaseMode, Letter4_Ui):
    def __init__(self, nickname):
        super(Letter4, self).__init__()
        self.nickname = nickname
        self.time = False
        self.friend = False
        self.setupUi(self)
        self.line_edits = []
        self.line_edits_filled = []
        self.create_fields(24, self.line_edits)
        self.words = [word.rstrip() for word in open('слова из 4 букв.txt', 'r', encoding='utf-8').readlines()]
        self.n = 4
        self.attempts = 0
        self.hidden_word = random.choice(self.words)
        self.click_btn()


class Letter5(BaseMode, Letter5_Ui):
    def __init__(self, nickname):
        super(Letter5, self).__init__()
        self.nickname = nickname
        self.time = False
        self.friend = False
        self.setupUi(self)
        self.line_edits = []
        self.line_edits_filled = []
        self.create_fields(30, self.line_edits)
        self.words = [word.rstrip() for word in open('слова из 5 букв.txt', 'r', encoding='utf-8').readlines()]
        self.n = 5
        self.attempts = 0
        self.hidden_word = random.choice(self.words)
        self.click_btn()


class Letter6(BaseMode, Letter6_Ui):
    def __init__(self, nickname):
        super(Letter6, self).__init__()
        self.nickname = nickname
        self.time = False
        self.friend = False
        self.setupUi(self)
        self.line_edits = []
        self.line_edits_filled = []
        self.create_fields(36, self.line_edits)
        self.words = [word.rstrip() for word in open('слова из 6 букв.txt', 'r', encoding='utf-8').readlines()]
        self.n = 6
        self.attempts = 0
        self.hidden_word = random.choice(self.words)
        self.click_btn()


class TimeMode(Letter5):
    def __init__(self, nickname):
        super(TimeMode, self).__init__(nickname)
        self.t = Timer()
        self.time = True
        self.t.start()
        self.label.setText("<html><head/><body><p align=\"center\">На время</p></body></html>")


class FriendWord(Letter5):
    def __init__(self, nickname, word):
        super(FriendWord, self).__init__(nickname)
        self.hidden_word = word
        self.friend = True
        self.label.setText("<html><head/><body><p align=\"center\">Слово друга</p></body></html>")


class ResWindow(QWidget, Result_Ui):
    def __init__(self, nickname, word, n, attempts, victory=False, final_time=None, friend=False):
        super(ResWindow, self).__init__()
        self.friend = friend
        self.final_time = final_time
        self.victory = victory
        self.nickname = nickname
        self.n = n
        self.attempts = attempts
        self.word = word
        self.setupUi(self)
        self.design()
        self.click_btn()

    def design(self):
        if self.victory:
            self.resultLabel.setText('Победа!')
            self.resultLabel.setStyleSheet('''font-size: 20pt;
                                                color: green;
                                                font-weight: bold;
                                                background-color: qlineargradient(spread:pad, x1:1, y1:1, x2:0, y2:0, 
                                                stop:0 rgba(81, 0, 135 ,0), stop:0.427447 
                                                rgba(41, 61, 132, 0), stop:1 rgba(155, 79, 165, 0));''')
            if not self.friend:
                if self.final_time is not None:
                    if 290 < self.final_time < 301:
                        self.pointsLabel.setText(f'Очков начислено: +1')
                    elif self.final_time <= 290:
                        self.pointsLabel.setText(f'Очков начислено: +{round((300 - self.final_time) / 10)}')
                    else:
                        self.pointsLabel.setText(f'Очков начислено: 0')
                    self.attemptsLabel.setText(f'Времени затрачено: {self.final_time}с')
                else:
                    self.attemptsLabel.setText(f'Попыток затрачено: {self.attempts}')
                    self.pointsLabel.setText(f'Очков начислено: +{(7 - self.attempts) * self.n}')
            else:
                self.attemptsLabel.setText(f'Попыток затрачено: {self.attempts}')
        else:
            self.resultLabel.setText('Поражение!')
            self.resultLabel.setStyleSheet('''font-size: 20pt;
                                            color: red;
                                            font-weight: bold;
                                            background-color: qlineargradient(spread:pad, x1:1, y1:1, x2:0, y2:0, 
                                            stop:0 rgba(81, 0, 135 ,0), stop:0.427447 
                                            rgba(41, 61, 132, 0), stop:1 rgba(155, 79, 165, 0));''')
            if not self.friend:
                if self.final_time is not None:
                    self.attemptsLabel.setText(f'Времени затрачено: {self.final_time}с')
                    self.pointsLabel.setText(f'Очков отнято: -5')
                else:
                    self.attemptsLabel.setText(f'Попыток затрачено: {self.attempts}')
                    self.pointsLabel.setText(f'Очков отнято: -{self.n}')
            else:
                self.attemptsLabel.setText(f'Попыток затрачено: {self.attempts}')
        self.wordLabel.setText(f'Загаданное слово: {self.word}')
        if not self.friend:
            self.update_statistics()
        self.update_history()

    def update_statistics(self):
        with sqlite3.connect('wordly_db') as con:
            con.cursor().execute("""UPDATE statistics SET games = games + 1
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""", (self.nickname, ))
            con.commit()
            if self.victory:
                con.cursor().execute("""UPDATE statistics SET games_won = games_won + 1, 
                                        streak_of_victories = streak_of_victories + 1, 
                                        attempts = attempts + ? 
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""",
                                     (self.attempts, self.nickname))
                con.commit()

                con.cursor().execute("""UPDATE statistics SET max_streak = streak_of_victories
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?) AND 
                                        streak_of_victories > max_streak;""", (self.nickname, ))
                con.commit()

                attempts, games_won = con.cursor().execute("""SELECT attempts, games_won FROM statistics 
                                        WHERE user_id = (SELECT id FROM user 
                                        WHERE nickname = ?)""", (self.nickname, )).fetchone()
                average_attempts = round(attempts / games_won, 1)
                con.cursor().execute(f"""UPDATE statistics SET average_attempts = {average_attempts:.1f}
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""", (self.nickname, ))
                con.commit()

                if self.final_time is not None:
                    if 290 < self.final_time < 301:
                        points = 1
                    elif self.final_time <= 290:
                        points = round((300 - self.final_time) / 10)
                    else:
                        points = 0
                    con.cursor().execute("""UPDATE statistics SET points = points + ?
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""",
                                         (points, self.nickname))
                    con.commit()
                else:
                    con.cursor().execute("""UPDATE statistics SET points = points + ?
                                            WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""",
                                         ((7 - self.attempts) * self.n, self.nickname))
                    con.commit()
            else:
                con.cursor().execute("""UPDATE statistics SET streak_of_victories = 0, points = points - ?
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?);""",
                                     (self.n, self.nickname))
                con.commit()
            games_won, games = con.cursor().execute("""SELECT games_won, games FROM statistics 
                                        WHERE user_id = (SELECT id FROM user 
                                        WHERE nickname = ?)""", (self.nickname, )).fetchone()
            win_percentage = round(games_won / games * 100)
            con.cursor().execute("""UPDATE statistics SET win_percentage = ?
                                        WHERE user_id = (SELECT id FROM user WHERE nickname = ?)""",
                                 (win_percentage, self.nickname))
            con.commit()

    def update_history(self):
        with sqlite3.connect('wordly_db') as con:
            if self.victory:
                res = 'победа'
            else:
                res = 'поражение'
            con.cursor().execute("""INSERT INTO history (user_id, datetime, word, result) 
                                    values ((SELECT id FROM user 
                                    WHERE nickname = ?), ?, ?, ?)""", (self.nickname,
                                                                       datetime.datetime.now().strftime(
                                                                           "%d-%b-%Y %H:%M"), self.word, res))
            con.commit()

    def click_btn(self):
        self.backBtn.clicked.connect(self.back)
        self.newGameBtn.clicked.connect(self.new_game)

    def back(self):
        self.main = Main(self.nickname)
        self.close()
        self.main.show()

    def new_game(self):
        if self.n == 4:
            self.letter4 = Letter4(self.nickname)
            self.close()
            self.letter4.show()
        elif self.n == 5:
            if self.final_time is not None:
                self.time_mode = TimeMode(self.nickname)
                self.close()
                self.time_mode.show()
            elif self.friend:
                self.open_friend_mode()
            else:
                self.letter5 = Letter5(self.nickname)
                self.close()
                self.letter5.show()
        elif self.n == 6:
            self.letter6 = Letter6(self.nickname)
            self.close()
            self.letter6.show()

    def open_friend_mode(self):
        symbol_error = False
        len_error = False
        while True:
            if symbol_error:
                word, ok_pressed = QInputDialog.getText(
                    self, "Слово другу", "Только буквы русского алфавита (кроме ё)!")
            elif len_error:
                word, ok_pressed = QInputDialog.getText(
                    self, "Слово другу", "5 букв!!!!!!!!!!!!!!!!!!")
            else:
                word, ok_pressed = QInputDialog.getText(
                    self, "Слово другу", "Введите слово из 5 букв.")
            if ok_pressed:
                if not all(1040 <= ord(i) <= 1103 for i in word):
                    symbol_error = True
                    len_error = False
                elif len(word) != 5:
                    len_error = True
                    symbol_error = False
                else:
                    self.friend_mode = FriendWord(self.nickname, word)
                    self.close()
                    self.friend_mode.show()
                    break
            else:
                break


class Timer:
    def __init__(self):
        self._start_time = None

    def start(self):
        """Запуск нового таймера"""
        self._start_time = time.perf_counter()

    def stop(self):
        """Отстановить таймер и сообщить о времени вычисления"""
        elapsed_time = time.perf_counter() - self._start_time
        self._start_time = None
        return elapsed_time


def except_hook(cls, exception, traceback):
    sys.__excepthook__(cls, exception, traceback)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    form = Entrance()
    form.show()
    sys.excepthook = except_hook
    sys.exit(app.exec())
