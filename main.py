import json, os, threading, math
from urllib.request import urlopen
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

class Converter(App):
    def build(self):
        self.title = 'Currency Exchange'
        Window.clearcolor = (0.06,0.09,0.15,1)
        self.rates = {}; self.date = ''; self.busy = False
        self.cache = os.path.join(self.user_data_dir,'rates.json')
        root = BoxLayout(orientation='vertical', padding=dp(22), spacing=dp(12))
        def label(text, size=18, height=44):
            return Label(text=text,font_size=dp(size),size_hint_y=None,height=dp(height))
        def button(text, callback):
            b=Button(text=text,size_hint_y=None,height=dp(52),background_normal='',background_color=(0.12,0.42,0.37,1)); b.bind(on_release=callback); return b
        root.add_widget(label('Конвертер валют',25,65))
        root.add_widget(label('Отдаёте'))
        self.amount=TextInput(text='100',multiline=False,font_size=dp(26),size_hint_y=None,height=dp(58),input_type='number')
        root.add_widget(self.amount)
        codes=('USD','AZN','EUR','RUB','TRY','GBP','GEL','JPY','CNY','AED','KZT','CHF','CAD','AUD','UAH','INR')
        self.src=Spinner(text='USD',values=codes,size_hint_y=None,height=dp(50)); root.add_widget(self.src)
        root.add_widget(button('Поменять валюты местами',self.swap))
        root.add_widget(label('Получаете'))
        self.dst=Spinner(text='AZN',values=codes,size_hint_y=None,height=dp(50)); root.add_widget(self.dst)
        self.result=label('—',32,64); self.result.color=(0.45,0.91,0.73,1); root.add_widget(self.result)
        self.rate_label=label('',15,34); root.add_widget(self.rate_label)
        self.status=label('Загрузка курсов…',13,50); root.add_widget(self.status)
        root.add_widget(button('Обновить курсы',self.refresh))
        root.add_widget(label('Курсы: ExchangeRate-API (exchangerate-api.com)',11,35))
        for w in (self.amount,self.src,self.dst): w.bind(text=self.calculate)
        try:
            with open(self.cache,encoding='utf-8') as f: self.apply(json.load(f),True)
        except (OSError,ValueError,KeyError): pass
        self.refresh(); return root
    def swap(self,*args): self.src.text,self.dst.text=self.dst.text,self.src.text
    def calculate(self,*args):
        try:
            n=float(self.amount.text.replace(',','.').strip()); rate=self.rates[self.dst.text]/self.rates[self.src.text]
            if not math.isfinite(n) or n<0 or not math.isfinite(n*rate): raise ValueError()
            self.result.text=f'{n*rate:,.2f} {self.dst.text}'.replace(',',' ')
            self.rate_label.text=f'1 {self.src.text} = {rate:.6g} {self.dst.text}'
        except (ValueError,KeyError,ZeroDivisionError): self.result.text='—'; self.rate_label.text=''
    def apply(self,data,cached=False):
        if data.get('result')!='success' or not data.get('rates'): raise ValueError('No rates')
        self.rates=data['rates']; self.date=data.get('time_last_update_utc','')[:16]
        self.status.text=('Сохранённые курсы: ' if cached else 'Обновлено: ')+self.date
        self.calculate()
    def refresh(self,*args):
        if self.busy: return
        self.busy=True; self.status.text='Загрузка курсов…'
        def worker():
            try:
                with urlopen('https://open.er-api.com/v6/latest/USD',timeout=15) as response: data=json.load(response)
                if data.get('result')!='success' or not data.get('rates'): raise ValueError()
                try:
                    os.makedirs(self.user_data_dir,exist_ok=True)
                    with open(self.cache,'w',encoding='utf-8') as f: json.dump(data,f)
                except OSError: pass
                Clock.schedule_once(lambda dt:self.finished(data),0)
            except Exception: Clock.schedule_once(lambda dt:self.finished(None),0)
        threading.Thread(target=worker,daemon=True).start()
    def finished(self,data):
        self.busy=False
        if data: self.apply(data)
        else: self.status.text=('Нет сети. Курсы: '+self.date) if self.rates else 'Нет курсов. Проверьте интернет.'

if __name__=='__main__': Converter().run()
