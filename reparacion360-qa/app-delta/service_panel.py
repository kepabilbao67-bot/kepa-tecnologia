import json, subprocess, threading, tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from panel_windows import interpret, build as windows_panel
from panel_v4 import build as multi_panel
R=Path(__file__).resolve().parent
def report():
    data=json.loads((R/'diagnostic.json').read_text(encoding='utf-8-sig'))
    rows=[interpret(c) for c in data['checks']]
    result={'utc':data['utc'],'mode':'READ_ONLY','findings':rows,'quotes':'PROVISIONAL_NOT_APPROVED','repair_enabled':False}
    (R/'technical_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8'); return rows
def build(root):
    root.title('KEPA REPARACION 360 - Servicio QA'); root.geometry('650x720')
    status=tk.StringVar(value='Sin diagnostico actualizado')
    ttk.Label(root,text='KEPA REPARACION 360',font=('Segoe UI',22)).pack(pady=18)
    def finish():
        try: windows_panel(tk.Toplevel(root),report()); status.set('Informe generado; presupuestos provisionales')
        except Exception as e: status.set('Informe no disponible: '+type(e).__name__)
        button.config(state='normal')
    def scan():
        button.config(state='disabled'); status.set('Diagnostico en curso')
        def worker():
            try: subprocess.run(['powershell.exe','-NoProfile','-File',str(R/'diagnostic.ps1')],check=True,timeout=180,capture_output=True); root.after(0,finish)
            except Exception: root.after(0,lambda:(status.set('Diagnostico fallido'),button.config(state='normal')))
        threading.Thread(target=worker,daemon=True).start()
    button=ttk.Button(root,text='Diagnosticar Windows ahora',command=scan); button.pack(pady=8)
    ttk.Button(root,text='Consultar informe existente',command=finish).pack(pady=8)
    ttk.Button(root,text='Otros dispositivos',command=lambda:multi_panel(tk.Toplevel(root))).pack(pady=8)
    def show_qa():
        from fixture_v14 import run
        messagebox.showinfo('QA aislada',json.dumps(run(),indent=2))
    ttk.Button(root,text='Prueba reparacion QA desechable',command=show_qa).pack(pady=8)
    def intervention():
        from linked_case import build as form
        form(tk.Toplevel(root))
    ttk.Button(root,text='Plan de intervencion QA',command=intervention).pack(pady=8)
    def history():
        from history import build as form
        form(tk.Toplevel(root))
    ttk.Button(root,text='Historial y PDF QA',command=history).pack(pady=8)
    def crm():
        from unified import build as form
        form(tk.Toplevel(root))
    ttk.Button(root,text='Circuito comercial unificado QA',command=crm).pack(pady=8)
    from web_panel import build as web_requests
    ttk.Button(root,text='Solicitudes web y seguimiento QA',command=lambda:web_requests(tk.Toplevel(root))).pack(pady=8)
    from ledger_panel import build as ledger
    ttk.Button(root,text='Registro economico simulado',command=lambda:ledger(tk.Toplevel(root))).pack(pady=8)
    from advisory_panel import build as advisory
    ttk.Button(root,text='Asistente tecnico IA QA',command=lambda:advisory(tk.Toplevel(root))).pack(pady=8)
    ttk.Label(root,textvariable=status).pack(pady=8); return button
if __name__=='__main__':
    import sys
    root=tk.Tk(); b=build(root); root.update()
    if '--self-test' in sys.argv:
        assert not b.instate(['disabled']); root.destroy(); print('UI_PASS=1')
    elif '--scan-test' in sys.argv:
        b.invoke()
        def verify():
            if b.instate(['disabled']): root.after(250,verify); return
            try:
                assert len(json.loads((R/'technical_report.json').read_text())['findings'])==20
                print('GUI_SCAN_PASS=1'); root.destroy()
            except Exception: root.destroy(); raise
        root.after(250,verify); root.after(190000,root.destroy); root.mainloop()
    else: root.mainloop()












