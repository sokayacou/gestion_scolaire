from .personne import PersonInvalidError, Personne
from datetime import datetime
class Etudiant(Personne):
    "Classe Etudiant pour bien organiser les données des étudiants"

    def __init__(self, nom, prenom, email, annee_dentree):
        super().__init__(nom, prenom, email)
        if not annee_dentree.isdigit() or int(annee_dentree) < 1970 or int(annee_dentree) > datetime.now().year:
            raise PersonInvalidError("Veuillez entrez une année valide entre 1970 et l'année en cours") 
        
        self._annee_dentree = annee_dentree
        self.notes = []
        self.moyenne  = 0.0

    @property
    def annee_dentree(self):
        return self._annee_dentree
    @annee_dentree.setter
    def annee_dentree(self, annee:str):
        an = annee.split()
        if not (int(annee) < 1970 or int(annee) > datetime.now().year):
            raise PersonInvalidError("Année d'entrée doit entre 1970 et 2026")
        self._annee_dentree = annee

    def en_dictio(self):
        return {"Nom": self.nom,
            "Prenom" : self.prenom,
            "Email":self.email,
            "Annee d'entree":self.annee_dentree,
            "Notes": [note.en_dictio() for note in self.notes]
            }
    
    def ajouter_note(self, note):
        self.notes.append(note)

    @classmethod
    def de_dictio(cls, dicto, ecole):
        etu =  cls(dicto.get("Nom"), dicto.get("Prenom"), dicto.get("Email"), dicto.get("Annee d'entree"))
        notes_de_dict = dicto.get("Notes",[])
        for note in notes_de_dict:
            code = note.get("Code de matiere")
            val_note = float(note.get("Note"))

            mat = next((m for m in ecole.matieres if m.code == code), None)
            if mat:
                mat.notesMat = val_note
                noteMat = Note(mat, val_note)
                etu.ajouter_note(noteMat)
        return etu

    
    def __str__(self):
        return super().__str__() + f"\nAnnée d'entrée : {self.annee_dentree}"
    
        

class Note:

    def __init__(self, matiere , note :float =0):
        self.matiere = matiere
        if  note < 0 or note > 20 or not isinstance(note, float):
            raise PersonInvalidError("Veuillez entrer un réel entre 0 et 20")
        else:
            self._note = note

    @property
    def note(self):
        return self._note
    @note.setter
    def note(self, val):
        if not (0 <= val <= 20) or not isinstance(val, float):
            raise PersonInvalidError("La note doit être un réel compris entre 0 et 20")
        else:
            self._note = val
    def en_dictio(self):
        return {
            "Code de matiere":self.matiere.code,
            "Note" : self.note
        }
    def de_dictio(cls, dicto):
        return cls(
                    dicto.get("Code de matiere"),
                    dicto.get("Note")
                    )
    
    def __str__(self):
        return self.matiere.__str__() + f"\nNote : {self.note}"
    
