import pandas as pd
import numpy as np
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (QMainWindow,
                               QVBoxLayout,
                               QHBoxLayout,
                               QPushButton,
                               QLineEdit,
                               QWidget,
                               QStackedLayout,
)

import matplotlib
from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg,
    NavigationToolbar2QT as NavigationToolbar
)
matplotlib.use('QtAgg')

class MplCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)
        
class PlotResults(QMainWindow):
    def __init__(self, df, title="title", ylim=None):
        super().__init__()
        self.title = title
        self.time = np.arange(0, 500)*0.1
        self.ylim = ylim
        
        self.layout_main = QVBoxLayout()
        self.layout_ctrls = QHBoxLayout()
        self.layout_ctrls.setAlignment(Qt.AlignCenter)
        self.layout_stackedDisp = QStackedLayout()
        
        self.btn_left = QPushButton("<")
        self.btn_right = QPushButton(">")
        self.btn_left.setFixedSize(50, 40)
        self.btn_right.setFixedSize(50, 40)
        
        self.btn_left.clicked.connect(self.lastPage)
        self.btn_right.clicked.connect(self.nextPage)
        
        self.le_pageDisp = QLineEdit("1")
        self.le_pageDisp.setFixedSize(60, 50)
        self.le_pageDisp.setAlignment(Qt.AlignCenter)
        self.le_pageDisp.textChanged.connect(self.validateInupt)

        self.layout_ctrls.addWidget(self.btn_left)
        self.layout_ctrls.addWidget(self.le_pageDisp)
        self.layout_ctrls.addWidget(self.btn_right)
        self.layout_main.addLayout(self.layout_ctrls)
        
        self.df = df.copy()*1000
        self.df.insert(0, 'Time', self.time)
        
        widget_all = self.plot_all_on_one()
        self.layout_stackedDisp.addWidget(widget_all)
        self.plot_each_group()

        self.layout_main.addLayout(self.layout_stackedDisp)
        
        # A widget to hold everything
        w_main = QWidget()
        w_main.setLayout(self.layout_main)
        
        # Set the central widget of the Window.
        self.setCentralWidget(w_main)
    
    def lastPage(self):
        page = int(self.le_pageDisp.text())
        if page > 1:
            page -= 1
            self.le_pageDisp.setText(str(page))
            self.layout_stackedDisp.setCurrentIndex(page-1)
    
    def nextPage(self):
        page = int(self.le_pageDisp.text())
        if page < self.layout_stackedDisp.count():
            page += 1
            self.le_pageDisp.setText(str(page))
            self.layout_stackedDisp.setCurrentIndex(page-1)
            
    def enterPage(self):
        page = int(self.le_pageDisp.text())
        if page <= self.layout_stackedDisp.count() and page > 0:
            self.layout_stackedDisp.setCurrentIndex(page-1)
            
    def validateInupt(self):
        self.validator = QIntValidator(1, self.layout_stackedDisp.count())
        self.le_pageDisp.setValidator(self.validator)
        if self.le_pageDisp.hasAcceptableInput():
            self.le_pageDisp.setStyleSheet("color: black")
            self.enterPage()
            self.le_pageDisp.setValidator(None)
        else:
            self.le_pageDisp.setStyleSheet("color: red")
            self.le_pageDisp.setValidator(None)
    
    # def readDataFrames(self):
    #     self.df_loaded = []
    #     for key in self.keys:
    #         self.df_loaded.append(self.df[key])
        
    #     self.df_columns =[]    
    #     for df in self.df_loaded:
    #         self.df_columns.append(df.columns.tolist())
    
    def plot_all_on_one(self):
        subWindow_all = MplCanvas()
        layout_subWindow_all = QVBoxLayout()
        for col in list(self.df.columns)[1:]:
            self.df.plot(ax=subWindow_all.axes, x='Time', y=col, kind='line', ylim=self.ylim, title=self.title+"-ALL", xlabel="Time (ms)", ylabel="Voltage ($\mu V$)", grid=True, legend=False)
            
        toolbar_all = NavigationToolbar(subWindow_all, self)
        layout_subWindow_all.addWidget(toolbar_all)
        layout_subWindow_all.addWidget(subWindow_all)
        
        
        widget_all = QWidget()
        widget_all.setLayout(layout_subWindow_all)
        return widget_all
    
    def plot_each_group(self):
        for col in list(self.df.columns)[1:]:
            layout_subWindow = QVBoxLayout()
            subWindow = MplCanvas()
            
            self.df.plot(ax=subWindow.axes, x='Time', y=col, kind='line', ylim=self.ylim, title=self.title+"-"+col, xlabel="Time (ms)", ylabel="Voltage ($\mu V$)", grid=True, legend=False)
            toolbar = NavigationToolbar(subWindow, self)
            
            
            layout_subWindow.addWidget(toolbar)
            layout_subWindow.addWidget(subWindow)
            
            
            widget_holding_subWindows = QWidget()
            widget_holding_subWindows.setLayout(layout_subWindow)
            self.layout_stackedDisp.addWidget(widget_holding_subWindows)
        