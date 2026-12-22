import tkinter as tk,sqlite3,datetime
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from contextlib import closing
from web_import import ingest
def build(root,dbpath=None):
 p=dbpath or Path(__file__).with_name('web_requests_qa.sqlite'); root.title('Solicitudes web QA'); tree=ttk.Treeview(root,columns=('device','issue','state','followup'),show='headings')
 for k in ('device','issue','state','followup'): tree.heading(k,text=k)
 tree.pack(fill='both',expand=True)
 def refresh():
  tree.delete(*tree.get_children())
  with closing(sqlite3.connect(p)) as db:
   with db:
    db.execute('CREATE TABLE IF NOT EXISTS web_requests(ref TEXT PRIMARY KEY,digest TEXT UNIQUE,device TEXT,issue TEXT,state TEXT,utc TEXT)');db.execute('CREATE TABLE IF NOT EXISTS web_followup(ref TEXT PRIMARY KEY,date TEXT NOT NULL)')
   for ref,*v in db.execute('SELECT w.ref,w.device,w.issue,w.state,f.date FROM web_requests w LEFT JOIN web_followup f ON w.ref=f.ref'): tree.insert('', 'end',iid=ref,values=v)
 def load(path):
  with closing(sqlite3.connect(p)) as db: result=ingest(db,path)
  refresh();return result
 def choose():
  path=filedialog.askopenfilename(filetypes=[('JSON','*.json')]);
  if path:
   try: messagebox.showinfo('QA',load(path))
   except Exception: messagebox.showerror('QA','Solicitud rechazada')
 def follow():
  if not tree.selection():return
  ref=tree.selection()[0]
  with closing(sqlite3.connect(p)) as db:
   with db:
    db.execute('UPDATE web_requests SET state=? WHERE ref=?',('QA_FOLLOWUP',ref));db.execute('INSERT OR IGNORE INTO web_followup VALUES(?,?)',(ref,(datetime.date.today()+datetime.timedelta(days=1)).isoformat()))
  refresh()
 ttk.Button(root,text='Importar solicitud JSON',command=choose).pack(); b=ttk.Button(root,text='Programar seguimiento local QA',command=follow);b.pack();refresh();return tree,load,b
