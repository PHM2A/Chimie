import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import os
import math
import csv
import regex as re
import numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
def load_data(file_path,encoding=None):   
    with open(file_path, 'r', encoding=encoding) as f:
       
        i=0
        while True:
            line = f.readline()
            i+=1
            if not line:
                break
            # contenu = line.split(sep)
            if(line.strip()[0].isdigit()):
                # print("debut de donnée ligne",i)
                break
        contenu = f.read(1024*1024)  # Lire les premiers 1 Mo pour trouver l'encodage
        f.seek(0)
        try:
            dial = csv.Sniffer().sniff(contenu, delimiters=',;\t')
            sep = dial.delimiter
            # print(sep)
        except:
            # print("erreur valeure par defaut (',')")
            sep = ','
       
    col = [ "Time","Height","Area","Area.1","Norm. Area"," BL","Area/Height","Component"]
    
    # return pd.read_csv(file_path,encoding = encoding , sep=',', header=None, names = col)
    return pd.read_csv(file_path,encoding = encoding , sep=',', header=None, names = col,skiprows=i-1)

def calculInd(val,alcane):
    if math.isnan(val):
        return val
    if(val == alcane.Time.max()):
        return 3000
    if(val > alcane.Time.max()):
        return ">3000"
        # raise ValueError("calcul impossible valeur",val, "superieure au max des alcanes ",alcane.Time.max())  # shorthand for 'raise ValueError()'
    if(val < alcane.Time.min()):
        return "<600"
        # raise ValueError("calcul impossible valeur",val, "inferieure au min des alcanes ",alcane.Time.min())
    dfn = alcane.iloc[alcane[alcane.Time <= val ].Time.idxmax()]
    dfN = alcane.iloc[alcane[alcane.Time > val ].Time.idxmin()]
    # n = int(dfn.Component[4:-1])
    n =int(re.findall('[0-9][0-9]*', dfn.Component)[0])
    i = 100 * (n + ((np.log10(val) - np.log10(dfn.Time)) / (np.log10(dfN.Time) - np.log10(dfn.Time))))
    # ~ print("inice = ",i)
    
    if(math.isnan(i)):
        msg = "calcul impossible: temps {} entre les alcanes {} et {} avec n=C{}".format(val,dfn.Time,dfN.Time,n)
        raise ValueError(msg)  
    # i = math.nan
    return int(i)


class SimpleFooterCanvas(canvas.Canvas):
    """
    Pied de page simple réutilisable
    """
    def __init__(self, *args, **kwargs):
        self.footer_data = kwargs.pop('footer_data', {})
        canvas.Canvas.__init__(self, *args, **kwargs)
        self.pages = []
    
    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()
    
    def save(self):
        total_pages = len(self.pages)
        
        for page in self.pages:
            self.__dict__.update(page)
            self._draw_footer(total_pages)
            canvas.Canvas.showPage(self)
        
        canvas.Canvas.save(self)
    
    def _draw_footer(self, total_pages):
        page_width = self._pagesize[0]
        
        # Configuration par défaut
        doc_ref = self.footer_data.get('reference', 'NON-REF')
        company = self.footer_data.get('company', '')
        show_page_num = self.footer_data.get('show_page_num', True)
        
        # Position Y du footer
        footer_y = 20
        
        # Ligne de séparation
        self.setStrokeColorRGB(0.7, 0.7, 0.7)
        self.setLineWidth(0.5)
        self.line(50, footer_y + 10, page_width - 50, footer_y + 10)
        
        # Police et couleur
        self.setFont("Helvetica", 8)
        self.setFillColorRGB(0.4, 0.4, 0.4)
        
        # Texte gauche: Référence
        self.drawString(50, footer_y, f"Ref: {doc_ref}")
        
        # Texte centre: Société
        if company:
            self.drawCentredString(page_width / 2, footer_y, company)
        
        # Texte droite: Numéro de page
        if show_page_num:
            page_text = f"Page {self._pageNumber}/{total_pages}"
            self.drawRightString(page_width - 50, footer_y, page_text)





def create_comprehensive_report(df, filename="rapport_complet.pdf",alcane = "alcane_file"):
    doc = SimpleDocTemplate(filename, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    alcane = alcane.split("/")[-1]
    style_right = ParagraphStyle(name='right', parent=styles[
                                    'Heading2'], alignment=TA_RIGHT)
    # Titre et introduction
    polarite = re.findall('[A-Z]*[pP]ol', alcane)[0]
    elements.append(Paragraph(polarite, style=style_right))
    elements.append(Paragraph("RAPPORT ANALYTIQUE", styles['Title']))
    elements.append(Spacer(1, 0.1*inch))
    
    echantillon = filename.split("/")[-1][7:-8]
    elements.append(Paragraph("Données: " + echantillon, styles['Heading2']))
    elements.append(Paragraph("Alcane: " + alcane, styles['Heading2']))
    # info_data = [
    #     ['Nombre total de lignes', str(len(df))],
    #     ['Nombre total de colonnes', str(len(df.columns))],
    #     ['Colonnes', ', '.join(df.columns.tolist())],
    #     ['Types de données', ', '.join([str(dtype) for dtype in df.dtypes])]
    # ]
    # info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    # info_table.setStyle(TableStyle([
    #     ('BACKGROUND', (0, 0), (-1, 0), colors.white),
    #     ('GRID', (0, 0), (-1, -1), 1, colors.black),
    #     ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    # ]))
    
    
    # Statistiques descriptives
    elements.append(Paragraph("STATISTIQUES DESCRIPTIVES", styles['Heading2']))
    stats_df = df.describe(include='all')
    stats_data = df.dropna(axis=0, how='all')
    stats_data = pd.concat([stats_data['Time'], stats_data['indice'],stats_data['Area'],stats_data['Area.1'],stats_data['Component']], axis=1)
    stats_data["Component"]=" "*100
    stats_data = stats_data.reset_index(drop=True)
    list_data = [["index"]+stats_data.columns.tolist()] + stats_data.reset_index().values.tolist()
  
    
    stats_table = Table(list_data)
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
    ]))
    elements.append(stats_table)

    footer_config = {
        'reference': echantillon,
        'company': polarite,
        'show_page_num': True
    }
    # print(stats_table)
    def my_canvas_maker(*args, **kwargs):
        return SimpleFooterCanvas(*args, footer_data=footer_config, **kwargs)
    
    doc.build(elements, canvasmaker=my_canvas_maker)

    # doc.build(elements)  

class FileSelectorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sélection de fichiers")
        self.root.geometry("600x500")
        
        # Variables pour stocker les chemins
        self.input_files = []
        self.reference_file = ""
        self.output_dir = ""
        
        self.create_widgets()
    
    def create_widgets(self):
        # Style
        style = ttk.Style()
        style.configure("TButton", padding=6, relief="flat", background="#ccc")
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Sélection des fichiers d'entrée
        ttk.Label(main_frame, text="Fichiers d'entrée:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_listbox = tk.Listbox(main_frame, height=5)
        self.input_listbox.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        input_buttons_frame = ttk.Frame(main_frame)
        input_buttons_frame.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Button(input_buttons_frame, text="Ajouter fichiers", 
                  command=self.add_input_files).pack(side=tk.LEFT, padx=2)
        ttk.Button(input_buttons_frame, text="Supprimer sélection", 
                  command=self.remove_input_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(input_buttons_frame, text="Vider la liste", 
                  command=self.clear_input_files).pack(side=tk.LEFT, padx=2)
        
        # Sélection du fichier de référence
        ttk.Label(main_frame, text="Fichier Alcane:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.reference_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.reference_var, state='readonly', 
                 width=50).grid(row=4, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(main_frame, text="Parcourir", 
                  command=self.select_reference_file).grid(row=4, column=1, padx=5)
        
        # Sélection du dossier de sauvegarde
        ttk.Label(main_frame, text="Dossier de sauvegarde:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.output_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.output_var, state='readonly', 
                 width=50).grid(row=6, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(main_frame, text="Parcourir", 
                  command=self.select_output_dir).grid(row=6, column=1, padx=5)
        
        # Bouton de traitement
        ttk.Button(main_frame, text="Traiter les fichiers", 
                  command=self.process_files).grid(row=7, column=0, columnspan=2, pady=20)
        self.varcvs = tk.BooleanVar()
        self.varpdf = tk.BooleanVar()
        self.varcvs.set(True)
        self.varpdf.set(True)
        # Créer les checkboxes
        checkbox_frame = ttk.Frame(main_frame)
        checkbox_frame.grid(row=7, column=1, columnspan=2, pady=20)
        tk.Checkbutton(checkbox_frame, text="Générer Fichiers CSV", variable=self.varcvs).grid(row=0, column=0, sticky=tk.W)
        tk.Checkbutton(checkbox_frame, text="Générer rapports PDF", variable=self.varpdf).grid(row=1, column=0, sticky=tk.W)
        
        # Barre de     
        self.progress = ttk.Progressbar(main_frame)
        self.progress.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Configuration du redimensionnement
        main_frame.columnconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def add_input_files(self):
        files = filedialog.askopenfilenames(
            title="Sélectionnez les fichiers d'entrée",
            
        )
        for file in files:
            if file not in self.input_files:
                self.input_files.append(file)
                self.input_listbox.insert(tk.END, os.path.basename(file))
    
    def remove_input_file(self):
        selection = self.input_listbox.curselection()
        if selection:
            index = selection[0]
            self.input_listbox.delete(index)
            self.input_files.pop(index)
    
    def clear_input_files(self):
        self.input_listbox.delete(0, tk.END)
        self.input_files = []
    
    def select_reference_file(self):
        file = filedialog.askopenfilename(
            title="Sélectionnez le fichier Alcane",
            
        )
        if file:
            self.reference_file = file
            self.reference_var.set(file)
    
    def select_output_dir(self):
        directory = filedialog.askdirectory(title="Sélectionnez le dossier de sauvegarde")
        if directory:
            self.output_dir = directory
            self.output_var.set(directory)
    
    def process_files(self):
        # Validation
        if not self.input_files:
            messagebox.showerror("Erreur", "Veuillez sélectionner au moins un fichier d'entrée")
            return
        if not self.reference_file:
            messagebox.showerror("Erreur", "Veuillez sélectionner un fichier Alcane")
            return
        if not self.output_dir:
            messagebox.showerror("Erreur", "Veuillez sélectionner un dossier de sauvegarde")
            return
        if not (self.varcvs.get() or self.varpdf.get()):
            messagebox.showerror("Erreur", "Veuillez sélectionner au moins une option de sortie (CSV ou PDF)")
            return
        
        try:
            
            alcane = load_data(self.reference_file, encoding = 'ISO-8859-1')
            alcane = alcane[alcane.Component.str.contains("#\*\*[Cc][0-9]", na=False)]
            alcane.Time = alcane.Time.astype(float)
            alcane.reset_index(drop=True, inplace=True)
            # print(alcane)
            confirmation = ""
            fichier = ""
            for i,fic in enumerate(self.input_files):
                fichier = fic
                data = load_data(fic, encoding='ISO-8859-1')
                data = data[:-3]
                data.Time = pd.to_numeric(data.Time, errors='coerce')
                                               
                dt = data.Time.apply(lambda x : calculInd(x,alcane))
                dt = dt.astype('Int64', errors='ignore')  
                df = pd.DataFrame([["[min]","[µV]","[µV·s]","[%]","[%]","","[s]","Name"]],columns=data.columns)              
                data["indice"] = dt               
                data = pd.concat([df,data],axis=0)
                fichier = self.output_dir+"/indice_"+fic.split("/")[-1]
                
                data.reset_index(drop=True,inplace=True)
                if(self.varcvs.get()):
                    data.to_csv(fichier,sep=",")
                if(self.varpdf.get()):
                    create_comprehensive_report(data, filename=fichier+".pdf",alcane=self.reference_file)
                confirmation+=fichier+"\n"
                self.progress.config(value = 100*(i+1)/len(self.input_files) )
            msg= "Fichiers traités avec succès: \n"+confirmation  
                
            
            messagebox.showinfo("Succès", f"Traitement terminé!\n{len(self.input_files)} fichiers traités.")
        
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: en traitaint le fichier : {fichier} avec le fichier alcane: {self.reference_file} \n{str(e)}")
        
        finally:
            self.progress.stop()

# Lancement de l'application
if __name__ == "__main__":
    root = tk.Tk()
    app = FileSelectorApp(root)    
    root.mainloop()