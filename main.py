"""Приложение для учёта заявок и оборудования ИТ-отдела."""
import tkinter as tk
from tkinter import ttk, messagebox
from database import init_db, add_ticket, get_tickets, update_ticket_status, add_equipment, get_equipment

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Учёт заявок и оборудования ИТ-отдела')
        self.geometry('980x620')
        self.minsize(800, 500)
        init_db()
        self.build_ui()
        self.refresh_tickets()
        self.refresh_equipment()

    def build_ui(self):
        ttk.Label(self, text='Система учёта заявок и оборудования ИТ-отдела', font=('Arial', 16, 'bold')).pack(pady=12)
        tabs = ttk.Notebook(self)
        tabs.pack(fill='both', expand=True, padx=12, pady=8)
        self.ticket_tab = ttk.Frame(tabs, padding=10)
        self.equipment_tab = ttk.Frame(tabs, padding=10)
        tabs.add(self.ticket_tab, text='Заявки')
        tabs.add(self.equipment_tab, text='Оборудование')
        self.build_tickets()
        self.build_equipment()

    def build_tickets(self):
        form = ttk.LabelFrame(self.ticket_tab, text='Новая заявка', padding=8)
        form.pack(fill='x')
        self.t_author = tk.StringVar(); self.t_subject = tk.StringVar(); self.t_priority = tk.StringVar(value='Средний')
        ttk.Label(form, text='Заявитель').grid(row=0, column=0, sticky='w', padx=4)
        ttk.Entry(form, textvariable=self.t_author, width=22).grid(row=0, column=1, padx=4)
        ttk.Label(form, text='Тема').grid(row=0, column=2, sticky='w', padx=4)
        ttk.Entry(form, textvariable=self.t_subject, width=32).grid(row=0, column=3, padx=4)
        ttk.Label(form, text='Приоритет').grid(row=0, column=4, sticky='w', padx=4)
        ttk.Combobox(form, textvariable=self.t_priority, values=['Низкий','Средний','Высокий'], state='readonly', width=12).grid(row=0, column=5, padx=4)
        ttk.Button(form, text='Добавить', command=self.create_ticket).grid(row=0, column=6, padx=6)
        cols = ('id','author','subject','priority','status','created')
        self.ticket_tree = ttk.Treeview(self.ticket_tab, columns=cols, show='headings', height=15)
        for col, title, width in [('id','№',45),('author','Заявитель',150),('subject','Тема',300),('priority','Приоритет',100),('status','Статус',130),('created','Создана',150)]:
            self.ticket_tree.heading(col, text=title); self.ticket_tree.column(col, width=width, anchor='w')
        self.ticket_tree.pack(fill='both', expand=True, pady=10)
        bar = ttk.Frame(self.ticket_tab); bar.pack(fill='x')
        ttk.Button(bar, text='Обновить список', command=self.refresh_tickets).pack(side='left')
        ttk.Button(bar, text='Выполнить выбранную заявку', command=self.close_ticket).pack(side='left', padx=8)

    def build_equipment(self):
        form = ttk.LabelFrame(self.equipment_tab, text='Добавить оборудование', padding=8); form.pack(fill='x')
        self.e_name = tk.StringVar(); self.e_inv = tk.StringVar(); self.e_user = tk.StringVar(); self.e_state = tk.StringVar(value='В эксплуатации')
        for i, (label, var, width) in enumerate([('Наименование',self.e_name,22),('Инв. номер',self.e_inv,16),('Ответственный',self.e_user,20)]):
            ttk.Label(form, text=label).grid(row=0,column=i*2,sticky='w',padx=4)
            ttk.Entry(form,textvariable=var,width=width).grid(row=0,column=i*2+1,padx=4)
        ttk.Label(form,text='Состояние').grid(row=0,column=6,padx=4)
        ttk.Combobox(form,textvariable=self.e_state,values=['В эксплуатации','На обслуживании','Списано'],state='readonly',width=17).grid(row=0,column=7,padx=4)
        ttk.Button(form,text='Добавить',command=self.create_equipment).grid(row=0,column=8,padx=6)
        cols=('id','name','inventory','responsible','state')
        self.e_tree=ttk.Treeview(self.equipment_tab,columns=cols,show='headings',height=17)
        for col,title,width in [('id','№',50),('name','Наименование',260),('inventory','Инвентарный номер',180),('responsible','Ответственный',200),('state','Состояние',180)]:
            self.e_tree.heading(col,text=title); self.e_tree.column(col,width=width,anchor='w')
        self.e_tree.pack(fill='both',expand=True,pady=10)
        ttk.Button(self.equipment_tab,text='Обновить список',command=self.refresh_equipment).pack(anchor='w')

    def create_ticket(self):
        if not self.t_author.get().strip() or not self.t_subject.get().strip():
            messagebox.showwarning('Проверка данных','Заполните заявителя и тему заявки.'); return
        add_ticket(self.t_author.get().strip(),self.t_subject.get().strip(),self.t_priority.get())
        self.t_author.set(''); self.t_subject.set(''); self.refresh_tickets()

    def refresh_tickets(self):
        for item in self.ticket_tree.get_children(): self.ticket_tree.delete(item)
        for row in get_tickets(): self.ticket_tree.insert('', 'end', values=row)

    def close_ticket(self):
        selected=self.ticket_tree.selection()
        if not selected: messagebox.showinfo('Выбор','Выберите заявку в таблице.'); return
        ticket_id=self.ticket_tree.item(selected[0])['values'][0]
        update_ticket_status(ticket_id,'Выполнена'); self.refresh_tickets()

    def create_equipment(self):
        if not self.e_name.get().strip() or not self.e_inv.get().strip():
            messagebox.showwarning('Проверка данных','Заполните наименование и инвентарный номер.'); return
        try: add_equipment(self.e_name.get().strip(),self.e_inv.get().strip(),self.e_user.get().strip(),self.e_state.get())
        except Exception as exc: messagebox.showerror('Ошибка',f'Не удалось добавить запись: {exc}'); return
        self.e_name.set(''); self.e_inv.set(''); self.e_user.set(''); self.refresh_equipment()

    def refresh_equipment(self):
        for item in self.e_tree.get_children(): self.e_tree.delete(item)
        for row in get_equipment(): self.e_tree.insert('', 'end', values=row)

if __name__ == '__main__':
    App().mainloop()
