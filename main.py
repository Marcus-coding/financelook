import sys
import yfinance as yf
from PySide6.QtCore import QSize, Qt, QEvent
from PySide6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QMainWindow, QWidget, QHBoxLayout, QComboBox, QListWidget, QLineEdit, QListWidgetItem, QStackedWidget, QLabel, QStackedLayout, QTextBrowser
import pandas as pd

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import yahooquery as yq
from PySide6.QtGui import QFont, QBrush, QColor
import json







plt.style.use("dark_background")

yf.set_tz_cache_location("./cache")


class MplCanvas(FigureCanvas):
    def __init__(self, width=6, height=4,dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes =fig.add_subplot(111)
        super().__init__(fig)


class Collapsible(QWidget):
    def __init__(self, title: str, items: list[str]):
        super().__init__()
        self.layout = QVBoxLayout(self)
    
        self.toggle_button = QPushButton("▼" + title)
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(True)
        self.toggle_button.clicked.connect(self.toggle)



    
    def toggle(self):
        if self.toggle_button.isChecked():
            self.toggle_button.setText("▼ " + self.toggle_button.text()[2:])
            self.widgetlist.show()
        else:
            self.toggle_button.setText("▶ " + self.toggle_button.text()[2:])
            self.widgetlist.hide()

# Löschen alter Unternehmen
class MeinListWidget(QListWidget):
    def __init__(self, unternehmen_dict, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.unternehmen = unternehmen_dict

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            item = self.itemAt(event.position().toPoint())

            if item:
                if item.background().color() != QColor("red"):
                    item.setBackground(QBrush(QColor("red")))

                else:
                    item.setBackground(QBrush(QColor("transparent")))
        if event.button() == Qt.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if item and item.background().color() == QColor("red"):
                text = item.text()
                if text in self.unternehmen:
                    self.unternehmen.pop(text)
                    row = self.row(item)
                    self.takeItem(row)
                    with open("companies.json", "r", encoding="utf-8") as f:
                        lines = f.readlines()

                    with open("companies.json", "w", encoding="utf-8") as f:
                        for line in lines:
                            first, *_ =line.strip().split("; ")
                            if first != text:
                                f.write(line)


        super().mousePressEvent(event)






class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.Unternehmen = {}
        self.setWindowTitle("Financelook") #Titel

        #Zeitraum auswählen
        self.time = QComboBox()
        self.time.addItems(["1 Woche", "1 Monat", "3 Monate", "6 Monate", "1 Jahr"])
        self.time.currentTextChanged.connect(self.text_changed)
            
        
        self.canvas = MplCanvas(width=6, height= 4, dpi=100)
        


        
        widget = QWidget()
        
        self.setCentralWidget(widget)

        #Listwidget
        self.listwidget = MeinListWidget(self.Unternehmen)
        self.listwidget.addItems(self.Unternehmen.keys())
        self.listwidget.itemClicked.connect(self.company_selected)

        #Menü
        self.btn_graph = QPushButton("Graph")
        self.btn_report = QPushButton("Analysis")        

        self.btn_report.setCheckable(True)
        self.btn_graph.setCheckable(True)

        self.btn_graph.clicked.connect(self.show_graph)
        self.btn_report.clicked.connect(self.show_analysis)



        self.lineedit = QLineEdit()
        self.lineedit.setMaxLength(100)
        self.lineedit.setPlaceholderText("Gebe einen Ticker ein")
        self.lineedit.returnPressed.connect(self.text_edited)


        # news tab
        self.newslist = QListWidget()
        self.newslist.itemClicked.connect(self.open_news)
        font = QFont()
        font.setPointSize(15)
        self.newslist.setFont(font)




        #----------------Layout----------------------#


        # Layout Analysispage


        
        #Verteilung der Seite
        layoutmid1 = QVBoxLayout()       
        layoutpage1 = QHBoxLayout()
        layoutpage2 = QHBoxLayout()
        layoutbox = QVBoxLayout()
        layoutmeinMenu = QHBoxLayout()
        layoutleft = QVBoxLayout()
        layouthor = QHBoxLayout()
        layoutright2 = QHBoxLayout()


        # design layoutleft
        font = QFont()
        font.setPointSize(15)
        self.listwidget.setFont(font)
        self.lineedit.setFont(font)



        # Seite 1
        layoutleft.addWidget(self.lineedit)        
        layoutleft.addWidget(self.listwidget)
        layoutpage1.addLayout(layoutmid1, stretch = 5)
        layoutmid1.addWidget(self.time) 
        layoutmid1.addWidget(self.canvas)


        # Seite 2
        layoutpage2.addLayout(layoutright2, stretch=1)
        layoutright2.addWidget(self.newslist)
 

        
        #Layout Menü
        meinMenu = QWidget()                
        meinMenu.setLayout(layoutmeinMenu)        
        layoutmeinMenu.addWidget(self.btn_graph)
        layoutmeinMenu.addWidget(self.btn_report)
        self.stack = QStackedWidget()
        page1 = QWidget()
        page2 = QWidget()
        page1.setLayout(layoutpage1)
        page2.setLayout(layoutpage2)
        self.stack.addWidget(page1)
        self.stack.addWidget(page2)


        #Layout Rahmen
        layoutbox.addWidget(meinMenu, 0)
        layoutbox.addLayout(layouthor, 10)
        layouthor.addLayout(layoutleft, stretch= 1)
        layouthor.addWidget(self.stack, stretch=5)
        widget.setLayout(layoutbox)





    
        try:
            with open("companies.json", "r", encoding="utf-8") as f:
                for zeile in f:
                    zeile = zeile.strip()
                    if not zeile or ';' not in zeile: # korrupte oder leere Zeilen überspringen
                        continue
                    paar = zeile.strip().split("; ")
                    if len(paar) >= 2:
                        shortname = paar[0]
                        endticker = paar[1]
                        self.Unternehmen[shortname] = endticker
                        self.listwidget.addItem(str(shortname))     
        except FileNotFoundError:
            with open("companies.json", "w", encoding="utf-8") as f:
                pass



    def open_news(self, item:QListWidgetItem):
        import webbrowser
        webbrowser.open(item.data(Qt.UserRole))


    def show_graph(self):
        self.stack.setCurrentIndex(0)
        self.btn_graph.setChecked(True)
        self.btn_report.setChecked(False)


    def show_analysis(self):
        self.stack.setCurrentIndex(1)
        self.btn_report.setChecked(True)
        self.btn_graph.setChecked(False)

    #widgetlist (Unternehmensliste)
    #Auswahl des Unternehmens
    def companychange(self, shortname):
        try:
            ticker = self.Unternehmen.get(shortname)#return[shortname, ticker] 
            return[shortname, ticker] if ticker else None
        except Exception as e:
            print("Fehler in companychange: ", e)


    def company_selected (self, shortname):                
        if self.stack.currentIndex() == 0:
            items = self.listwidget.findItems(shortname.text(), Qt.MatchExactly)
            if items:
                item = items[0]
                self.listwidget.setCurrentItem(item)
                company = self.companychange(shortname.text())
                if company:
                    period = self.timedict(self.time.currentText())
                    self.graph(company, period)
        else:
            newsinfos = yf.Search(shortname.text(), news_count=50).news
            self.newslist.clear()
            for article in newsinfos:
                item =QListWidgetItem(article['title'])
                item.setData(Qt.UserRole, article['link'])
                self.newslist.addItem(item)




    #lineedit (Unternehmenseingabe)
    def text_edited (self):
            text = self.lineedit.text().strip()
            if not text:
                self.lineedit.clear()
                return
            
            try:
                ticker = yq.search(text)['quotes'][0]
                shortname = ticker['shortname']
                endticker = ticker['symbol']

                # wenn text = ticker => 1. if statement & shortname = Unternehmensname
                if shortname not in self.Unternehmen:
                    self.Unternehmen[shortname] = endticker
                    item = QListWidgetItem(shortname)
                    self.listwidget.addItem(item)
                    with open("companies.json", "a") as gespeicherte_Unternehmen:
                        gespeicherte_Unternehmen.write(f"{shortname}; {endticker}\n")
                    self.listwidget.setCurrentItem(item)
                    self.listwidget.sortItems()
                    self.graph([shortname, endticker], self.timedict(self.time.currentText()))
                    self.lineedit.setPlaceholderText("Unternehmen eingeben")
                else:
                    self.lineedit.setPlaceholderText("schon in der Liste!")
                    #self.lineedit.setPalette("red")
            except Exception as e:
                print("Fehler beim Suchen: ", e)
            self.lineedit.clear()
            

    #Dictionary um die Eingabe der combobox mit passenden Werten zu verschlüsseln
    def timedict(self, text):
        match text:
                case "1 Woche":
                    time = "7d"

                case "1 Monat":
                    time = "1mo"
                
                case "3 Monate":
                    time = "3mo"
            
                case "6 Monate":
                    time = "6mo"
                
                case "1 Jahr":
                    time ="1y"
                case _:
                    time ="6mo"
        return time
    
    #Dictionary reversed
    def timedictrev(self, text):
        match text:
            case "7d":
                time = "1 Woche"
            case "1mo":
                time = "1 Monat"
            case "3mo":
                time = "3 Monate"
            case "6mo":
                time = "6 Monate"
            case "1y":
                time = "1 Jahr"
            case _:
                time = "6 Monate"
        return time



    #Auswahl des Zeitraums
    def text_changed(self, text):
        time = self.timedict(text)
        current_text = self.listwidget.currentItem()
        if current_text:
            company = self.companychange(current_text.text())
            if company:
                self.graph(company, time)




        #Graph
    def graph(self,company, period):
        self.canvas.axes.clear()
        companyticker = company[1]
        data = yf.download(companyticker, period=period, auto_adjust=True)["Close"]
        
        self.canvas.axes.plot(data.index, data.values)
        self.canvas.axes.grid(True,color='#3c4343')
        companyname = company[0]
        self.canvas.axes.set_title(companyname + " über " + self.timedictrev(period))
        self.canvas.axes.set_xlabel("Datum")
        self.canvas.axes.set_ylabel("Preis in US Dollar")
        self.canvas.axes.set_xlim(data.index[0], data.index[-1])
        self.canvas.draw()






if __name__=="__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())