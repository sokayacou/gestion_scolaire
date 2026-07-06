import re
class PersonInvalidError(Exception):
    "Definition d'une classe pour la gestion des entrées invalides"

class Personne:
    "Definiton d'une classe personne"

    def __init__(self, nom, prenom, email):
        style =  r"^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]{2,}+(\.[a-zA-Z]{2,})+$"
        if not nom.strip() or not prenom.strip() :
            raise PersonInvalidError("Assurez vous que les champs nom et prenom ont été bien remplis")
        else:
            self._nom = nom
            self._prenom = prenom
        if not email.strip() or not re.match(style, email):
            raise PersonInvalidError("Veuillez bien saisir email (exemple@domaine.extension)")
        else:
            self.__email = email

    @property
    def nom(self):
        return self._nom
    @nom.setter
    def nom(self, name):
        if not name.strip():
            raise PersonInvalidError("Veuillez remplir le champ nom")
        else:
            self._nom = name
    @property
    def prenom(self):
        return self._prenom
    @prenom.setter
    def prenom(self, fName):
        if not fName.strip():
            raise PersonInvalidError("Veuillez remplir le champ prénom")
        else:
            self._prenom = fName
    @property
    def email(self):
        return self.__email
    
    @email.setter
    def email(self, mail):
        style =  r"^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]{2,}+(\.[a-zA-Z]{2,})+$"
        if not re.match(style, mail):
            raise PersonInvalidError("Email invalide")
        else:
            self.__email = mail

    def en_dictio(self)->dict:
        return {
            "Nom": self.nom,
            "Prenom" : self.prenom,
            "Email":self.email
        }
    @classmethod
    def de_dictio(cls, dicto:dict):
        if dicto:
            return cls(dicto.get("Nom"), dicto.get("Prenom"), dicto.get("Email"))
        
    def __str__(self):
        return f"Nom : {self.nom}\nPrénom : {self.prenom}\nEmail : {self.email}\n"
