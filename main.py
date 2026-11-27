import datafetch as df
import tkinter as tk
import json

r = tk.Tk()
r.title("Hydrogen Tool")
r.geometry("800x600")
text = tk.Text(r, wrap=tk.WORD)
text.pack(expand=True, fill='both')
text.insert("1.0", json.dumps(df.data, indent=4))
r.mainloop()