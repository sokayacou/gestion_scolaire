from tkinter import *
from tkinter import ttk, messagebox
from services.ecole import Ecole
from models.etudiant import *
from models.enseignant import *



class Application():
    
    def __init__(self, root):
        self.ecole = Ecole()
        self.root = root
        self.root.title("Gestion Scolaire")
        self.root.geometry("1200x600+0+0")
        self.root.config(bg="#919B9B")
        self.root.iconbitmap("iconecole.ico")

        self.ecole.matieres = self.ecole.charger_donnees("Matieres.json", Matiere)
        self.ecole.enseignants = self.ecole.charger_donnees("Enseignants.json", Enseignant)
        self.ecole.etudiants = self.ecole.charger_donnees("Etudiants.json", Etudiant)

        self.calculer_moyenne_etu()
        if self.ecole.etudiants:
            self.etu_meilleur  = self.trier_meilleur_etu()
            self.etu_moins_bon  = self.trier_moins_bon_etu()
            self.moyenne_generale_ecole = self.calculer_moyenne_generale_ecole()
        
        self.page_prev = None
        self.page_actu = None

        self.menu_frame = Frame(self.root,bg="#ADADAD", width=200)
        self.menu_frame.pack(side="left", fill=Y)

        self.contenu_frame = Frame(self.root,bg="#C912D6")
        self.contenu_frame.pack(side="right", expand=True, fill="both")

        self.frames = {}
        for F in (TableauBord, gestionEnseignants, gestionEtudiants, gestionMatieres, gestionNote):
            frame = F(self.contenu_frame,self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.bouton_menu("Tableau de Bord", TableauBord)
        self.bouton_menu("Gestion des Enseignants", gestionEnseignants)
        self.bouton_menu("Gestion des Etudiants", gestionEtudiants)
        self.bouton_menu("Gestion des Matières", gestionMatieres)
        self.bouton_menu("Gestion des Notes", gestionNote)

        
        
        self.afficher_page(TableauBord)

    def bouton_menu(self, texte, page):
        bouton = Button(self.menu_frame, text=texte, fg="white", bg="#1f2a40", activebackground="#2e3b55", activeforeground="white",relief = "flat", anchor="w",padx=20,pady=10, command=lambda:self.afficher_page(page))
        bouton.pack(fill="x")


    def afficher_page(self,page):
        """Permet affichage et la navigation entre les différentes pages"""
        self.page_prev = self.page_actu
        self.page_actu = page
        frame = self.frames[page]
        frame.tkraise()

    def calculer_moyenne_etu(self):
        for etu in self.ecole.etudiants:
            etu.moyenne = self.ecole.calculer_moyenne_etudiant(etu)

    def trier_meilleur_etu(self):
        if not self.ecole.etudiants:
            return None
        meilleur_etu = max(self.ecole.etudiants, key=lambda et:et.moyenne or 0)
        return meilleur_etu
    
    def trier_moins_bon_etu(self):
        if not self.ecole.etudiants:
            return None
        moins_bon = min(self.ecole.etudiants, key=lambda et:et.moyenne or 0)
        
        return moins_bon
    
    def calculer_moyenne_generale_ecole(self):
        if not self.ecole.etudiants:
            return 
        nbre_etu = len(self.ecole.etudiants)
        somme_moy = 0
        for et in self.ecole.etudiants:
            somme_moy += et.moyenne
        return round(somme_moy/nbre_etu, 3)

    def attribuer_mention(self, moyenne):
        if moyenne >= 18:
            return "Excellent"
        elif moyenne >= 16:
            return "Très Bien"
        elif moyenne >= 14:
            return "Bien"
        elif moyenne >= 12:
            return "Assez Bien"
        elif moyenne >= 10:
            return "Passable"
        else:
            return "Insuffisant"


    def generer_bulletin(self,etu):

        lignes = [
            f"{'*'*50}\n",
            f"Bulletin de Notes\n"
            f"{'*'*50}\n",
            f"Nom : {etu.prenom} {etu.nom}\n",
            f"Année d'entrée : {etu.annee_dentree}\n",
            f"{'-'*50}\n",
        ]
        lignes.append(f"{"Matières":<15}{"Code":<10}{"Notes":>10}")

        for n in etu.notes:
            lignes.append(f"{n.matiere.nomMat:<15}{n.matiere.code:<10}{n.matiere.notesMat:>10.3f}")
        lignes += [
            f"{'-'*50}\n" ,
            f"Moyenne  : {etu.moyenne}/20\n",
            f"{"-" * 50}\n",
            f"Mention : {self.attribuer_mention(etu.moyenne)}\n",
            "*" * 50,
        ]
        return "\n".join(lignes)

    def afficher_bulletin(self, etu):
        if not etu.notes:
            messagebox.showinfo("Information","Cet étudiant n'a pas de notes")
            return
        fenetre = Toplevel(self.root, border=5, takefocus=True)
        fenetre.title("Générer un Bulletin")
        fenetre.geometry("600x700+0+0")

        bulletin = self.generer_bulletin(etu)
        affiche = Label(fenetre, bg="white",text=bulletin, fg="black", font=("Arial", 15, "bold"))
        affiche.pack(expand=True, fill="both")

        def enregistrer_bulletin(bulletin):
            res=messagebox.askyesno("Enregistrement", "Voulez-vous enregistrer ce bulletin?")
            if not res:
                return
            
            mon_fichier = f"Bulletin_{etu.email.split("@")[0]}.txt"
            with open(mon_fichier   , "w", encoding="utf-8") as f:
                f.write(bulletin)
            fenetre.destroy()
            messagebox.showinfo("Succès",f"Bulletin enregistré avec sous le nom {etu.email.split("@")[0]}")


        Button(fenetre, text="Enregistrer",width=15, command=lambda:enregistrer_bulletin(bulletin), bg="#007bff",fg="white").pack(side="right",pady=5)
        Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left", pady=5)


class TableauBord(Frame):
    def __init__(self, parent, app): 
        super().__init__(parent, bg="white")
        label = Label(self, text="Tableau de Bord", font=("Arial", 15), bg="#F5F2F2")
        label.pack(pady=10)
        self.app = app
        
        bouton_actu = Button(self, text="Actualiser", bg="blue", fg="white", font=("Time",12, "bold"),command=self.actualiser)
        bouton_actu.pack(side="top",anchor="e" ,pady=15)

        btn_exit = Button(self,text="Quitter",bg="#E9E6E6", width=12,fg="black", font=("Arial",12, "bold"), command=lambda:self.app.root.destroy())
        btn_exit.pack(side="bottom", anchor="se",pady=15)
       
        frame = Frame(self)
        frame.pack(fill="both")
        frame_niveau = Frame(self)
        frame_niveau.pack(fill="both", pady=15)

        Label(frame, text="Statistiques d'Effectifs des Etudiants et Personnels de l'Ecole", width=70, bg="gray",fg="white",font=("Arial", 20, "italic")).pack(side="top", anchor="center", pady=10)

        self.statis_etu = Label(frame, text=f"Nombre d'Etudiants\n{len(self.app.ecole.etudiants)} inscrits",height=5,width=30, bg="blue", fg="white",font=("Arial",14))
        self.statis_etu.pack(anchor="w",side="left", padx=10, expand=True)

        self.statis_ens = Label(frame, text=f"Nombre d'Enseignants\n{len(self.app.ecole.enseignants)} affectés",height=5,width=30, bg="#981EB1", fg="white",font=("Arial",14))
        self.statis_ens.pack(anchor="w",side="left", padx=10, expand=True)

        self.statis_mat = Label(frame, text=f"Nombre de Matières\n{len(self.app.ecole.matieres)} enseignées",height=5,width=30, bg="#E9660F", fg="white",font=("Arial",14))
        self.statis_mat.pack(anchor="w",side="left", padx=10, expand=True)

        Label(frame_niveau, text="Statistiques de Niveau des Etudiants",width=30, bg="gray", fg="white",font=("Arial",20, "italic")).pack(fill="x", side="top", pady=10, expand=True)

        moy_ecole = Label(frame_niveau, text="Moyenne Générale de l'Ecole",height=5,width=30, bg="#B9300E", fg="black",font=("Arial",14))
        moy_ecole.pack(anchor="w",side="left", padx=10, expand=True)
        meilleur_etu = Label(frame_niveau, text="Meilleur Etudiant de l'Ecole",height=5,width=30, bg="#BE9523", fg="black",font=("Arial",14))
        meilleur_etu.pack(anchor="w",side="left", padx=10, expand=True)
        moins_bon_etu = Label(frame_niveau, text="Moins Bon Etudiant de l'Ecole ",height=5,width=30, bg="green", fg="black",font=("Arial",14))
        moins_bon_etu.pack(anchor="w",side="left", padx=10, expand=True)


        
        if self.app.ecole.etudiants:
            moy_ecole.config(text=f"Moyenne Générale de l'Ecole\nMoyenne: {self.app.moyenne_generale_ecole}")
            meilleur_etu.config(text=f"Meilleur Etudiant de l'Ecole\nNom:{self.app.etu_meilleur.nom} {self.app.etu_meilleur.prenom}\nEmail:{self.app.etu_meilleur.email}\nMoyenne:{self.app.etu_meilleur.moyenne}")
            moins_bon_etu.config(text=f"Moins Bon Etudiant de l'Ecole\nNom:{self.app.etu_moins_bon.nom} {self.app.etu_moins_bon.prenom}\nEmail:{self.app.etu_moins_bon.email}\nMoyenne:{self.app.etu_moins_bon.moyenne}")
        



    def actualiser(self):
        self.statis_etu.config(text=f"Etudiants\n{len(self.app.ecole.etudiants)} inscrits")
        self.statis_ens.config(text=f"Enseignants\n{len(self.app.ecole.enseignants)} affectés")
        self.statis_mat.config(text=f"Matières\n{len(self.app.ecole.matieres)} enseignées")
        self.app.calculer_moyenne_etu()
        self.app.etu_meilleur = self.app.trier_meilleur_etu()
        self.app.etu_moins_bon = self.app.trier_moins_bon_etu()
        self.app.moyenne_generale_ecole = self.app.calculer_moyenne_generale_ecole()
        

class gestionEtudiants(Frame):
    """Une classe d'interface graphique reservé à la gestion des étudiants"""
    def __init__(self, parent, app):
        super().__init__(parent, bg="white")
        self.app = app

        label = Label(self, text="Gestion des Etudiants", font=("Arial", 20, "bold"), bg="yellow", fg="black")
        label.pack(pady=5)
        
        self.stats = Frame(self, bg="#F7F4F4")
        self.stats.pack(expand=True,pady=10)
        
        Label(self.stats, text="Liste des Etudiants", fg='black', font=("Arial", 12, "bold")).pack(pady=15)
        self.affiche_list_etu = ttk.Treeview(self.stats, columns=("Nom","Prénom","Email","Année d'entrée"), show="headings")
        self.affiche_list_etu.heading("Nom",text="Nom")
        self.affiche_list_etu.heading("Prénom",text="Prénom")
        self.affiche_list_etu.heading("Email",text="Email")
        self.affiche_list_etu.heading("Année d'entrée",text="Année d'entrée")
        self.affiche_list_etu.pack(fill="both",side="left", expand=True, pady=5)

        defiler = Scrollbar(self.stats, orient="vertical", command=self.affiche_list_etu.yview)
        defiler.pack(side="left", fill="y")

        self.affiche_list_etu.config(yscrollcommand=defiler.set)
        self.afficher_etudiant()
        
        bouton_frame = Frame(self)
        bouton_frame.pack()
        frame = Frame(self)
        frame.pack()
        self.bouton_ajout_etu = Button(bouton_frame, text="Ajouter etudiant", width=15, height=1, font=("Arial", 12, "bold"), bg="#451174", fg="white", command=self.ajouter_etudiant)
        self.bouton_ajout_etu.pack(side="left",pady=10)
        self.bouton_modifier_etu = Button(bouton_frame, text="Modifier etudiant", width=15, height=1, font=("Arial", 12, "bold"), bg="#08236E", fg="white", command=self.modifier_etudiant)
        self.bouton_modifier_etu.pack(side="left",pady=10)
        self.bouton_supprimer_etu = Button(bouton_frame, text="Supprimer etudiant", width=18, height=1, font=("Arial", 12, "bold"), bg="#D60B37", fg="white",command=self.supprimer_etudiant)
        self.bouton_supprimer_etu.pack(side="left",pady=10)

        self.bouton_attribuer_notes_etu = Button(bouton_frame, text="Attribuer une note", width=18, height=1, font=("Arial", 12, "bold"), bg="#ABDF1D", fg="white",command=self.attribuer_note_a_etudiant)
        self.bouton_attribuer_notes_etu.pack(side="left",pady=10)
        self.bouton_visualiser_notes_etu = Button(frame, text="Visualiser les notes", width=18, height=1, font=("Arial", 12, "bold"), bg="#D65C0B", fg="white",command=self.visualiser_notes_etu)
        self.bouton_visualiser_notes_etu.pack(side="left",pady=10)
        self.bouton_trier_etu = Button(frame, text="Trier les étudiants", width=18, height=1, font=("Arial", 12, "bold"), bg="#D65C0B", fg="white",command=self.classer_etudiants)
        self.bouton_trier_etu.pack(side="left",pady=10)

        self.bouton_supprimer_etu.bind("<Delete>", self.supprimer_etudiant)
        self.recherche_etu = Label(frame, text="Recherche", font=("Arial", 12, "bold"), fg="black")
        self.recherche_etu.pack(side="left",pady=5)
        self.champ_recherche = Entry(frame, width=40, border=5)
        self.champ_recherche.pack(side="left", pady=5 )
        self.champ_recherche.bind("<KeyRelease>", self.rechercher_etudiant)

        exit = Frame(self, bg="white")
        exit.pack(fill="x")
        btn_exit = Button(exit,text="Quitter",bg="#E9E6E6", width=12,fg="black", font=("Arial",12, "bold"), command=lambda:self.app.root.destroy())
        btn_exit.pack(side="left",anchor="w", pady=15)
        bouton_retour = Button(exit,text="Retour", width=10, bg="gray", fg="white", font=("Arial", 12, "bold"), command=lambda:self.app.afficher_page(self.app.page_prev))
        bouton_retour.pack(side="right",anchor="e", pady=5)
        

    def afficher_etudiant(self, liste=None):
        if liste is None:
            liste = self.app.ecole.etudiants
        #Nettoyer le Tableau
        for etu in self.affiche_list_etu.get_children():
            self.affiche_list_etu.delete(etu)
        #Ajout des données dans le tableau
        for etu in liste:
            self.affiche_list_etu.insert("", "end", values=(etu.nom.upper(), etu.prenom.capitalize(), etu.email, etu.annee_dentree))
        self.app.calculer_moyenne_etu()
        
    def ajouter_etudiant(self):
        """Ajouter un étudiant à la liste"""
        fenetre = Toplevel(self)
        fenetre.title("Ajouter un etudiant")
        fenetre.geometry("300x300")

        Label(fenetre, text="Nom").pack(pady=5)
        nom_saisi = Entry(fenetre)
        nom_saisi.pack()
        Label(fenetre, text="Prénom").pack(pady=5)
        prenom_saisi = Entry(fenetre)
        prenom_saisi.pack()
        Label(fenetre, text="Email").pack(pady=5)
        email_saisi = Entry(fenetre)
        email_saisi.pack()
        Label(fenetre, text="Année d'entrée").pack(pady=5)
        annee_saisi = Entry(fenetre)
        annee_saisi.pack()

        def enregistrer(event=None):
            nom = nom_saisi.get().strip()
            prenom = prenom_saisi.get().strip()
            email = email_saisi.get().strip()
            annee = annee_saisi.get().strip()

            try:
                etu = Etudiant(nom, prenom, email, annee)
                self.app.ecole.ajouter_etudiant(etu)
                self.app.ecole.sauvegarder_donnees(self.app.ecole.etudiants, "Etudiants.json")
                self.afficher_etudiant()
                fenetre.destroy()
            except PersonInvalidError as e:
                messagebox.showerror("Erreur",str(e))

        Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side="right",pady=5)
        Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left", pady=5)

        self.app.calculer_moyenne_etu()

    def classer_etudiants(self):
        """Classe les étudiants par ordre de mérite"""
        if self.app.ecole.etudiants:
            self.app.ecole.etudiants.sort(key= lambda e :e.moyenne, reverse=True)
            self.app.ecole.sauvegarder_donnees(self.app.ecole.etudiants, "Etudiants.json")
            self.afficher_etudiant()

    def modifier_etudiant(self):
        """Modifie l'étudiant sélectionné"""
        select = self.affiche_list_etu.selection()
        if not select:
            messagebox.showerror("Erreur", "Aucun étudiant sélectionné")
        else:
            mc = messagebox.askyesno("Modification en cours", "⚠️Voulez-vous modifier cet étudiant ?")
            if not mc :
                self.afficher_etudiant
                return
            identif = select[0]
            self.indice_modif = self.affiche_list_etu.index(identif)
            if hasattr(self, "resultat_recherche"):
                et = self.resultat_recherche[self.indice_modif]
            else:
                et = self.app.ecole.etudiants[self.indice_modif]
            fenetre = Toplevel(self)
            fenetre.title("Modifier Etudiant")
            fenetre.geometry("300x300")

            Label(fenetre, text="Nom").pack(pady=5)
            nom_saisi = Entry(fenetre)
            nom_saisi.pack()
            nom_saisi.insert(0, str(et.nom))
            Label(fenetre, text="Prénom").pack(pady=5)
            prenom_saisi = Entry(fenetre)
            prenom_saisi.pack()
            prenom_saisi.insert(0, str(et.prenom))
            Label(fenetre, text="Email").pack(pady=5)
            email_saisi = Entry(fenetre)
            email_saisi.pack()
            email_saisi.insert(0, str(et.email))
            Label(fenetre, text="Année d'entrée").pack(pady=5)
            annee_saisi = Entry(fenetre)
            annee_saisi.pack()
            annee_saisi.insert(0, str(et.annee_dentree))

            def enregistrer():
                try:
                    nom = nom_saisi.get().strip()
                    prenom = prenom_saisi.get().strip()
                    email = email_saisi.get().strip()
                    annee = annee_saisi.get().strip()
                    self.app.ecole.modifier_etudiant(et,nom, prenom, email, annee)
                    self.app.ecole.sauvegarder_donnees(self.app.ecole.etudiants, "Etudiants.json")
                    self.afficher_etudiant()
                    if hasattr(self, "indice_modif"):
                        del self.indice_modif
                    fenetre.destroy()
                    self.champ_recherche.delete(0, END)
                    messagebox.showinfo('Succès', '✅Etudiant modifié avec succès')
                except PersonInvalidError as e:
                    messagebox.showerror("Erreur",str(e))

            Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side='right',pady=5)
            Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left")

            self.app.calculer_moyenne_etu()
            self.affiche_list_etu.selection_clear()

    def supprimer_etudiant(self, event=None):
        """Supprime l'étudiant sélectionné"""
        select = self.affiche_list_etu.selection()
        if not select:
            messagebox.showerror("Erreur", "❌ Veuillez sélectionner un etudiant")
        else:
            mes_confirme = messagebox.askyesno("Suppression en cours", "Voulez-vous retirer cet étudiant ?")
            if not mes_confirme:
                del self.index_supp
                self.afficher_etudiant
                return
            indice = select[0]
            self.index_supp = self.affiche_list_etu.index(indice)
            try:
                etu = self.app.ecole.etudiants[self.index_supp]
                if hasattr(self, "resultat_recherche") and self.resultat_recherche is not None:
                    et = self.resultat_recherche.pop(self.index_supp)
                    self.app.ecole.supprimer_etudiant(et.email)
                    self.champ_recherche.delete("0","end")
                else:
                    self.app.ecole.supprimer_etudiant(etu.email)
                self.app.ecole.sauvegarder_donnees(self.app.ecole.etudiants, "Etudiants.json")
                if hasattr(self, "index_supp"):
                    del self.index_supp

                messagebox.showinfo("Réussite", "✅Suppression a été avec succès")
            except PersonInvalidError as e:
                messagebox.showerror("Erreur", str(e))
        self.afficher_etudiant()
        self.app.calculer_moyenne_etu()
        self.affiche_list_etu.selection_clear()

    def rechercher_etudiant(self, event=None):
        mot_recherche = self.champ_recherche.get().strip().lower()

        #Nettoyer le tableau
        self.affiche_list_etu.delete(*self.affiche_list_etu.get_children())
        if not mot_recherche:
            self.afficher_etudiant(self.app.ecole.etudiants)
        else:
            self.resultat_recherche = self.app.ecole.rechercher_etudiant(mot_recherche)
            if not self.resultat_recherche:   
                self.affiche_list_etu.insert("", "end", values=("", "Aucun Résultat de recherche",""))
            else:
                self.afficher_etudiant(self.resultat_recherche)
    
    def attribuer_note_a_etudiant(self):
        """Attribue une note à l'étudiant sélectionné"""
        select = self.affiche_list_etu.selection()
        if not select:
            messagebox.showerror("Erreur", "❌ Veuillez sélectionner un etudiant")
        else:
            identif = select[0]
            self.indice = self.affiche_list_etu.index(identif)
            if hasattr(self, "resultat_recherche"):
                et = self.resultat_recherche[self.indice]
            else:
                et = self.app.ecole.etudiants[self.indice]
            fenetre = Toplevel(self)
            fenetre.title("Attribution de notes")
            fenetre.geometry("300x300")
            Label(fenetre, text="Code de Matière").pack(pady=5)
            code_saisi = Entry(fenetre, width=20)
            code_saisi.pack()
            Label(fenetre, text="Note").pack(pady=5)
            note_saisi = Entry(fenetre, width=20)
            note_saisi.pack() 

            def enregistrer():
                code = code_saisi.get().strip()
                note = float(note_saisi.get().strip())
                for mat in self.app.ecole.matieres:
                    if mat.code == code:
                        matiere = mat
                        break
                if not matiere :
                    messagebox.showinfo("Information", "Cette matière n'est pas enseignée")
                
                else:
                    if matiere.notesMat is not  None:
                        res = messagebox.askyesno("Information", "Cet étudiant à déjà une note pour cette matière.\nVoulez vous la modifier?")
                        if not res:
                            return
                        try:
                            notMat = next(n for n in et.notes if n.matiere.code == code)
                            if notMat:
                                notMat.note = note
                            matiere.notesMat = note
                            self.app.calculer_moyenne_etu()
                            self.app.ecole.sauvegarder_donnees(self.app.ecole.etudiants, "Etudiants.json")
                        except PersonInvalidError as e:
                            messagebox.showerror("Erreur", str(e))
                        return
                    else:
                        matiere.notesMat = note     
                        try:
                            self.app.ecole.attribuer_note(et, matiere, note)
                            fenetre.destroy()
                            self.app.ecole.sauvegarder_donnees(self.app.ecole.etudiants, "Etudiants.json")
                            if hasattr(self, "indice"):
                                del self.indice
                            messagebox.showinfo("Succès", "Note attribuée avec succès")

                        except PersonInvalidError as e:
                            messagebox.showerror("Erreur", str(e))

            Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side='right',pady=5)
            Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left", pady=5)
            self.app.calculer_moyenne_etu()
            self.affiche_list_etu.selection_set(())

    
    def visualiser_notes_etu(self):
        """Affiche les notes de l'étudiant sélectionné"""
        select = self.affiche_list_etu.selection()
        if not select:
            messagebox.showinfo("Information", "Veuillez sélectionner un étudiant pour afficher ses notes")
            return
        self.app.calculer_moyenne_etu()
        indice = select[0]
        self.indice_etu = self.affiche_list_etu.index(indice)
        if hasattr(self, "resultat_recherche"):
            etu = self.resultat_recherche[self.indice_etu]
        else:
            etu = self.app.ecole.etudiants[self.indice_etu]
        page_notes = self.app.frames[gestionNote]
        page_notes.liste_notes_etu.config(text=f"Notes de {etu.nom.upper()} {etu.prenom.capitalize()} {etu.email}")
        page_notes.afficher_note_etu(etu)
        if not hasattr(self, "btn_generer"):
            self.btn_generer = Button(page_notes, bg="#E45D0F", fg="white", text="Générer un Bulletin", width=20, font=("Arial", 15, "bold"), command=lambda:self.app.afficher_bulletin(etu))
            self.btn_generer.pack()
        else:
            self.btn_generer.config(command=lambda etu=etu:self.app.afficher_bulletin(etu))
    
        page_notes.label_moyenne.config(text=f"Moyenne de L'Etudiant : {etu.moyenne}")
        self.app.afficher_page(gestionNote)
        self.affiche_list_etu.selection_set(())

    


class gestionNote(Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="white")
        label = Label(self, text="Gestion des Notes", font=("Arial", 20), bg="blue")
        label.pack(pady=50)
        self.app = app

        self.statis_note = Frame(self, bg="#E4DEDE")
        self.statis_note.pack(pady=5)

        self.liste_notes_etu =Label(self.statis_note, text=f"Listes des notes", bg="#E4DEDE", fg="black", font=("Arial", 12,"bold"))
        self.liste_notes_etu.pack(pady=5)

        self.affiche_note = ttk.Treeview(self.statis_note, columns=("MATIERE","CODE","CREDITS","Moyenne de Matière"), show="headings")
        self.affiche_note.pack(fill="both", side="left")
        self.affiche_note.heading("MATIERE", text="MATIERE")
        self.affiche_note.heading("CODE", text="CODE DE MATIERE")
        self.affiche_note.heading("CREDITS", text="CREDITS")
        self.affiche_note.heading("Moyenne de Matière", text="MOYENNE DE MATIERE")
        
        defiler = Scrollbar(self.statis_note, orient="vertical", command=self.affiche_note.yview)
        defiler.pack(side="left", fill="y")

        self.affiche_note.config(yscrollcommand=defiler.set)

        

        self.label_moyenne = Label(self, text="MOYENNE DE L'ETUDIANT", font=("Time", 15, "bold"), bg="#D36C0D")
        self.label_moyenne.pack(padx=10, side="left")

        exit = Frame(self, bg="white")
        exit.pack(side="bottom",fill="x")
        btn_exit = Button(exit,text="Quitter",bg="#C70B0B", width=12,fg="black", font=("Arial",12, "bold"), command=lambda:self.app.root.destroy())
        btn_exit.pack(side="left",anchor="sw", pady=15)
        bouton_retour = Button(exit,text="Retour", width=10, bg="gray", fg="white", font=("Arial", 12, "bold"), command=lambda:self.app.afficher_page(self.app.page_prev))
        bouton_retour.pack(side="right",anchor="se", pady=5)


    def afficher_note_etu(self, etudiant):
        #Nettoyer la liste des notes
        self.affiche_note.delete(*self.affiche_note.get_children())
        #Afficher les notes dans le tableau
        if not etudiant.notes:
            self.affiche_note.insert("", "end", values=("", "Aucune note pour l'instant",""))
        for note in etudiant.notes:
            self.affiche_note.insert("", "end", values=(note.matiere.nomMat, note.matiere.code, note.matiere.credits, note.matiere.notesMat))

    
                    
            

class gestionEnseignants(Frame):
    """Page des Enseignants"""
    def __init__(self, parent, app):
        super().__init__(parent, bg="white")
        self.app = app
        label = Label(self, text="Gestion des Enseignants", font=("Arial", 20), bg="#DF4D29", fg="white")
        label.pack(pady=20)
        self.stats = Frame(self, bg="#D6CACA")
        self.stats.pack(pady= 10)
        Label(self.stats, text="Liste des enseignants",bg="#D6CACA" ,font=("Arial", 16)).pack(pady=10)
        self.affiche_list = ttk.Treeview(self.stats, columns=("Nom","Prénom","Email","Spécialité"), show="headings")
        self.affiche_list.heading("Nom",text="Nom")
        self.affiche_list.heading("Prénom",text="Prénom")
        self.affiche_list.heading("Email",text="Email")
        self.affiche_list.heading("Spécialité",text="Spécialité")
        self.affiche_list.pack(fill="both",side="left", expand=True)

        defiler = Scrollbar(self.stats, orient="vertical", command=self.affiche_list.yview)
        defiler.pack(side="left", fill="y")

        self.affiche_list.config(yscrollcommand=defiler.set)
        self.afficher_enseignant()

        self.bouton_frame = Frame(self)
        self.bouton_frame.pack(pady=5)
        self.bouton_ajout_ens = Button(self.bouton_frame, text="Ajouter enseignant", width=15, height=1, font=("Arial", 12, "bold"), bg="#451174", fg="white", command=self.ajouter_enseignant)
        self.bouton_ajout_ens.pack(pady=10,padx=10, side="left")
        self.bouton_modifier_ens = Button(self.bouton_frame, text="Modifier enseignant", width=15, height=1, font=("Arial", 12, "bold"), bg="#13087A", fg="white", command=self.modifier_enseignant)
        self.bouton_modifier_ens.pack(padx=10,pady=10, side="left")
        self.bouton_supprimer_ens = Button(self.bouton_frame, text="Supprimer enseignant", width=20, height=1, font=("Arial", 12, "bold"), bg="#F72A1B", fg="white", command=self.supprimer_enseignant)
        self.bouton_supprimer_ens.pack(padx=10,side="left",pady=10)

        exit = Frame(self, bg="white")
        exit.pack(fill="x")
        btn_exit = Button(exit,text="Quitter",bg="#DD0D0D", width=12,fg="black", font=("Arial",12, "bold"), command=lambda:self.app.root.destroy())
        btn_exit.pack(side="left",anchor="w", pady=15)
        bouton_retour = Button(exit,text="Retour", width=10, bg="gray", fg="white", font=("Arial", 12, "bold"), command=lambda:self.app.afficher_page(self.app.page_prev))
        bouton_retour.pack(side="right",anchor="e", pady=5)
        

    def afficher_enseignant(self):
        #Nettoyer le Tableau
        self.affiche_list.delete(*self.affiche_list.get_children())
        #Ajout des données
        for ens in self.app.ecole.enseignants:
            self.affiche_list.insert("", "end", values=(ens.nom.upper(), ens.prenom.capitalize(), ens.email, ens.specialite))
        
    def ajouter_enseignant(self):
        fenetre = Toplevel(self)
        fenetre.title("Ajouter un enseignant")
        fenetre.geometry("300x300")

        Label(fenetre, text="Nom").pack(pady=5)
        nom_saisi = Entry(fenetre)
        nom_saisi.pack()
        Label(fenetre, text="Prénom").pack(pady=5)
        prenom_saisi = Entry(fenetre)
        prenom_saisi.pack()
        Label(fenetre, text="Email").pack(pady=5)
        email_saisi = Entry(fenetre)
        email_saisi.pack()
        Label(fenetre, text="Spécialité").pack(pady=5)
        specialite_saisi = Entry(fenetre)
        specialite_saisi.pack()

        def enregistrer():
            nom = nom_saisi.get().strip()
            prenom = prenom_saisi.get().strip()
            email = email_saisi.get().strip()
            specialite = specialite_saisi.get().strip()

            try:
                ens = Enseignant(nom, prenom, email, specialite)
                self.app.ecole.ajouter_enseignant(ens)
                self.app.ecole.sauvegarder_donnees(self.app.ecole.enseignants, "Enseignants.json")
                self.afficher_enseignant()
                fenetre.destroy()
            except PersonInvalidError as e:
                messagebox.showerror(str(e))

        Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side='right',pady=5)
        Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left")

    def modifier_enseignant(self):
        """Modifie les enseignants"""
        select = self.affiche_list.selection()
        if not select:
            messagebox.showerror("Erreur", "Aucun enseignant sélectionné")
        else:
            res = messagebox.askyesno("Modification", "Voulez-vous modifier ct enseignant ?")
            if not res:
                return
            identif = select[0]
            self.indice_modif = self.affiche_list.index(identif)
            ens = self.app.ecole.enseignants[self.indice_modif]
            fenetre = Toplevel(self)
            fenetre.title("Modifier Enseignant")
            fenetre.geometry("300x300")

            Label(fenetre, text="Nom").pack(pady=5)
            nom_saisi = Entry(fenetre)
            nom_saisi.pack()
            nom_saisi.insert(0, str(ens.nom))
            Label(fenetre, text="Prénom").pack(pady=5)
            prenom_saisi = Entry(fenetre)
            prenom_saisi.pack()
            prenom_saisi.insert(0, str(ens.prenom))
            Label(fenetre, text="Email").pack(pady=5)
            email_saisi = Entry(fenetre)
            email_saisi.pack()
            email_saisi.insert(0, str(ens.email))
            Label(fenetre, text="Spécialité").pack(pady=5)
            specialite_saisi = Entry(fenetre)
            specialite_saisi.pack()
            specialite_saisi.insert(0, str(ens.specialite))

            def enregistrer():
                try:
                    nom = nom_saisi.get().strip()
                    prenom = prenom_saisi.get().strip()
                    email = email_saisi.get().strip()
                    specialite = specialite_saisi.get().strip()
                    self.app.ecole.modifier_enseignant(ens,nom, prenom, email, specialite)
                    self.app.ecole.sauvegarder_donnees(self.app.ecole.enseignants, "Enseignants.json")
                    self.afficher_enseignant()
                    if hasattr(self, "indice_modif"):
                        del self.indice_modif
                    fenetre.destroy()
                    messagebox.showinfo('Succès', 'Enseignant modifié avec succès')
                except PersonInvalidError as e:
                    messagebox.showerror("Erreur",str(e))

            Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side='right',pady=5)
            Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left")

    def supprimer_enseignant(self):
        
        select = self.affiche_list.selection()
        if not select:
            messagebox.showerror("Erreur", "Veuillez sélectionner un enseignant")
        else:
            indice = select[0]
            index_supp = self.affiche_list.index(indice)
            try:
                ens = self.app.ecole.enseignants[index_supp] 
                self.app.ecole.supprimer_enseignant(ens.email)
                self.app.ecole.sauvegarder_donnees(self.app.ecole.enseignants, "Enseignants.json")
                
            except PersonInvalidError as e:
                messagebox.showerror("Erreur", str(e))
        self.afficher_enseignant()

class gestionMatieres(Frame):
    """Page des matières"""
    def __init__(self, parent,app):
        self.app=app
        super().__init__(parent, bg="white")
        label = Label(self, text="Gestion des Matières", font=("Arial", 20), bg="green")
        label.pack(pady=50)

        self.statis_mat = Frame(self, bg="#E4DEDE")
        self.statis_mat.pack(pady=5)

        Label(self.statis_mat, text="Liste des Matières", bg="#E4DEDE", fg="black", font=("Arial", 12,"bold")).pack(pady=5)

        self.affiche_mat = ttk.Treeview(self.statis_mat, columns=("MATIERE","CODE","CREDITS"), show="headings")
        self.affiche_mat.pack(fill="both", side="left")
        self.affiche_mat.heading("MATIERE", text="MATIERE")
        self.affiche_mat.heading("CODE", text="CODE DE MATIERE")
        self.affiche_mat.heading("CREDITS", text="CREDITS")
        
        defiler = Scrollbar(self.statis_mat, orient="vertical", command=self.affiche_mat.yview)
        defiler.pack(side="left", fill="y")

        self.affiche_mat.config(yscrollcommand=defiler.set)

        self.afficher_matiere()

        self.bouton_frame = Frame(self)
        self.bouton_frame.pack(pady=5)
        self.bouton_ajout_mat = Button(self.bouton_frame, text="Ajouter matière", width=15, height=1, font=("Arial", 12, "bold"), bg="#451174", fg="white", command=self.ajouter_matiere)
        self.bouton_ajout_mat.pack(pady=10,padx=10, side="left")
        self.bouton_modifier_mat = Button(self.bouton_frame, text="Modifier matière", width=15, height=1, font=("Arial", 12, "bold"), bg="#1648B4", fg="white", command=self.modifier_matiere)
        self.bouton_modifier_mat.pack(pady=10,padx=10, side="left")
        self.bouton_supprimer_mat = Button(self.bouton_frame, text="Supprimer matière", width=20, height=1, font=("Arial", 12, "bold"), bg="#CE1414", fg="white", command=self.supprimer_matiere)
        self.bouton_supprimer_mat.pack(side="left",pady=10,padx=10)

        exit = Frame(self, bg="white")
        exit.pack(fill="x")
        btn_exit = Button(exit,text="Quitter",bg="red", width=12,fg="black", font=("Arial",12, "bold"), command=lambda:self.app.root.destroy())
        btn_exit.pack(side="left",anchor="w", pady=15)
        bouton_retour = Button(exit,text="Retour", width=10, bg="gray", fg="white", font=("Arial", 12, "bold"), command=lambda:self.app.afficher_page(self.app.page_prev))
        bouton_retour.pack(side="right",anchor="e", pady=5)
        

    def afficher_matiere(self):
        #Nettoyer le Tableau
        self.affiche_mat.delete(*self.affiche_mat.get_children())
            
        #Ajout des données
        for mat in self.app.ecole.matieres:
            self.affiche_mat.insert("", "end", values=(mat.nomMat, mat.code, mat.credits))
        
    def ajouter_matiere(self):
        fenetre = Toplevel(self)
        fenetre.title("Ajouter une matière")
        fenetre.geometry("300x300")

        Label(fenetre, text="Nom Matière").pack(pady=5)
        nom_saisi = Entry(fenetre)
        nom_saisi.pack()
        Label(fenetre, text="Code de Matière").pack(pady=5)
        code_saisi = Entry(fenetre)
        code_saisi.pack()
        Label(fenetre, text="Coefficients").pack(pady=5)
        credits_saisi = Entry(fenetre)
        credits_saisi.pack() 

        def enregistrer():
            nom = nom_saisi.get().strip()
            code = code_saisi.get().strip()
            credits = float(credits_saisi.get().strip())

            try:
                mat = Matiere(nom, code, credits)
                self.app.ecole.ajouter_matiere(mat)
                self.app.ecole.sauvegarder_donnees(self.app.ecole.matieres, "Matieres.json")
                self.afficher_matiere()
                fenetre.destroy()
            except PersonInvalidError as e:
                messagebox.showerror(str(e))

        Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side='right',pady=5)
        Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left")

    def modifier_matiere(self):
        select = self.affiche_mat.selection()
        if not select:
            messagebox.showerror("Erreur", "Aucune matière sélectionnée")
        else:
            identif = select[0]
            self.indice_modif = self.affiche_mat.index(identif)
            mat = self.app.ecole.matieres[self.indice_modif]
            fenetre = Toplevel(self)
            fenetre.title("Modifier Matière")
            fenetre.geometry("300x300")

            Label(fenetre, text="Nom Matière").pack(pady=5)
            nom_saisi = Entry(fenetre)
            nom_saisi.pack()
            nom_saisi.insert(0, mat.nomMat)
            Label(fenetre, text="Code de Matière").pack(pady=5)
            code_saisi = Entry(fenetre)
            code_saisi.pack()
            code_saisi.insert(0, mat.code)
            Label(fenetre, text="Coefficients").pack(pady=5)
            credits_saisi = Entry(fenetre)
            credits_saisi.pack()
            credits_saisi.insert(0, str(mat.credits))

            def enregistrer():
                nomMat = nom_saisi.get().strip().capitalize()
                code = code_saisi.get().strip()
                credits = float(credits_saisi.get().strip())

                try:
                    self.app.ecole.modifier_matiere(mat,nomMat, code, credits)
                    self.app.ecole.sauvegarder_donnees(self.app.ecole.matieres, "Matieres.json")
                    self.afficher_matiere()
                    if hasattr(self, "indice_modif"):
                        del self.indice_modif
                    fenetre.destroy()
                    messagebox.showinfo('Succès', 'Matière modifiée avec succès')
                except PersonInvalidError as e:
                    messagebox.showerror("Erreur",str(e))

            Button(fenetre, text="Enregistrer",width=15, command=enregistrer, bg="#007bff",fg="white").pack(side='right',pady=5)
            Button(fenetre, text="Quitter",width=15, command=fenetre.destroy, bg="red", fg="white").pack(side="left")

    def supprimer_matiere(self):
        select = self.affiche_mat.selection()
        if not select:
            messagebox.showerror("Erreur", "Veuillez sélectionner un enseignant")
        else:
            indice = select[0]
            index_supp = self.affiche_mat.index(indice)
            try:
                mat = self.app.ecole.matieres[index_supp] 
                self.app.ecole.supprimer_matiere(mat.code)
                self.app.ecole.sauvegarder_donnees(self.app.ecole.matieres, "Matieres.json")
                
            except PersonInvalidError as e:
                messagebox.showerror("Erreur", str(e))
        self.afficher_matiere()


