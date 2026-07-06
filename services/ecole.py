from models.enseignant import *
from models.etudiant import *
from models.personne import PersonInvalidError
from datetime import datetime
import os,  json

class Ecole:

    def __init__(self):
        self.enseignants :list[Enseignant] = []
        self.etudiants: list[Etudiant] = []
        self.matieres : list[Matiere] = []
    
    #Gestion des étudiants
    def ajouter_etudiant(self, etudiant):
        if not etudiant.nom.strip() or not etudiant.prenom.strip() or not etudiant.email.strip() or not etudiant.annee_dentree.strip():
            raise PersonInvalidError("Veuillez saisir les champs correctement")
        elif any(e.email == etudiant.email.strip() for e in self.etudiants):
            raise PersonInvalidError("Cet étudiant existe déjà")
        elif not etudiant.annee_dentree.isdigit() or int(etudiant.annee_dentree) < 1970 or int(etudiant.annee_dentree) > datetime.now().year:
            raise PersonInvalidError("Veuillez entrez une année valide entre 1970 et l'année en cours") 
        else:
            self.etudiants.append(etudiant)
            return True

    def modifier_etudiant(self,etu, new_nom,new_prenom,new_email,new_annee):
        if not new_annee.isdigit() or int(new_annee) < 1970 or int(new_annee) > datetime.now().year:
            raise PersonInvalidError("Veuillez entrez une année valide entre 1970 et l'année en cours") 
        
        if etu in self.etudiants:
            for et in self.etudiants:
                if et == etu:
                    continue
                if et.email == new_email :
                    raise PersonInvalidError("Cet étudiant existe déjà")                  
            etu.nom = new_nom
            etu.prenom = new_prenom
            etu.email = new_email
            etu.annee_d_entree = new_annee
            return True
        raise PersonInvalidError("Etudiant introuvable")
            
    def supprimer_etudiant(self, mail:str):
        if not mail.strip():
            raise PersonInvalidError("Saisir l'email de l'étudiant à supprimer")
        for e in self.etudiants:
            if e.email == mail.strip():
                self.etudiants.remove(e)
                return True
        else:
            raise PersonInvalidError("Aucun étudiant correspondant trouvé")
    
    def  rechercher_etudiant(self, mot_recherche:str):
        mot = mot_recherche.lower().strip()
        if not mot:
            return self.etudiants
        else:
            return [ e for e in self.etudiants if mot in e.nom.lower() or mot in e.prenom.lower()]
       
    
    def lister_etudiants(self):
        if not self.etudiants:
            print("La liste des étudiants est vide actuellement")
        print(f"{'-'*30}")
        for e in self.etudiants:
            print(e)
            print(f"{'-'*30}")
        
    #Gestion des enseignants
    def ajouter_enseignant(self, enseignant):
        if not enseignant.nom.strip() or not enseignant.prenom.strip() or not enseignant.email.strip() or not enseignant.specialite.strip():
            raise PersonInvalidError("Veuillez saisir les champs correctement")
        if any(ens.email == enseignant.email.strip() for ens in self.enseignants):
            raise PersonInvalidError("Cet enseignant existe déjà")
        else:
            self.enseignants.append(enseignant)
            return True
    
    
    def modifier_enseignant(self,ens,new_nom ,new_prenom,new_email,specialites):
        if ens in self.enseignants :
            for e in self.enseignants:
                if e == ens:
                    continue
                if e.email == new_email:
                    raise PersonInvalidError("Cet enseignant existe déjà")        
            ens.nom = new_nom
            ens.prenom = new_prenom
            ens.email = new_email
            ens.specilite = specialites
            return True
        else:
            raise PersonInvalidError("Enseignant introuvable")
        

    
    def supprimer_enseignant(self, mail:str):
        if not mail.strip():
            raise PersonInvalidError("Saisir l'email de l'enseignant à supprimer")
        for ens in self.enseignants:
            if ens.email == mail.strip():
                self.enseignants.remove(ens)
                return True

        else:
            raise PersonInvalidError("Aucun enseignant correspondant trouvé")
        
    

    def lister_enseignants(self):
        if not any(self.enseignants):
            print("La liste des étudiants est vide actuellement")
        for ens in self.enseignants:
            print(ens)
            print(f"{'-'*30}")

    #Gestion des Matieres
    def ajouter_matiere(self, matiere) :
        if any(m.code == matiere.code for m in self.matieres):
            raise PersonInvalidError("Cette matière apparait déjà dans la liste des matières")
        else:
            self.matieres.append(matiere)

    def modifier_matiere(self,mat, new_matiere, new_code,new_credit):
        if mat in self.matieres:
            for m in self.matieres:
                if m == mat:
                    continue
                if mat.code == m.code:
                    raise PersonInvalidError("Cette matière apparait déjà dans la liste des matières")
            mat.nom = new_matiere
            mat.code = new_code
            mat.credit = new_credit
        else:
            raise PersonInvalidError("Matière non trouvée")
    
    def supprimer_matiere(self, code:str):
        if not code.strip() :
            raise PersonInvalidError("Veuillez saisir le code de la matière :")
        for matiere in self.matieres:
            if matiere.code == code.strip():
                self.matieres.remove(matiere)
        raise PersonInvalidError("Aucune Matière correspondante trouvée")


    #Gestion des notes 
    def attribuer_note(self, etudiant:Etudiant, matiere, val_note:float ):
        if  val_note < 0 or val_note > 20 or not isinstance(val_note, (int,float)):
            raise PersonInvalidError("Attention ! Les notes doivent être des réels compris entre 0 et 20")
        else:
            note = Note(matiere, val_note)
            etudiant.ajouter_note(note)
        
    def calculer_moyenne_etudiant(self, etudiant:Etudiant):
        if not etudiant.notes:
            return 0
        total_pondere = 0
        total_credits = 0
        for note in etudiant.notes:
            total_credits += note.matiere.credits
            total_pondere += note.matiere.notesMat * note.matiere.credits
        if total_credits == 0 or total_pondere == 0:
            return 0
        else:
            return round(total_pondere/total_credits, 3)

    def charger_donnees(self, fichier, classe):
        if not os.path.exists(fichier):
            return []
        try:
            with open(fichier, "r") as f:
                liste = json.load(f)
            if classe == Etudiant:
                return [Etudiant.de_dictio(e,ecole=self) for e in liste]
            else:
                return [classe.de_dictio(e) for e in liste]
        except json.JSONDecodeError:
            return []

    def sauvegarder_donnees(self, Liste, fichier):
        if not os.path.exists(fichier):
            with open(fichier, "w", encoding="utf-8") as f:
                json.dump([], f, indent=4)
        else:
            liste = [e.en_dictio() for e in Liste]
            with open(fichier, "w", encoding="utf-8") as f:
                json.dump(liste, f, indent=4)
