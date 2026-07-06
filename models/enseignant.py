from models.personne import Personne, PersonInvalidError

#Classe des enseignants
class Enseignant(Personne):
    "Definition de la classe enseignant"
    def __init__(self, nom, prenom, email, specialite ):
        super().__init__(nom, prenom, email)
        self._specialite = specialite

    @property
    def specialite(self):
        return self._specialite
    @specialite.setter
    def specialite(self, specilities):
        if not specilities:
            raise PersonInvalidError("Spécialité obligatoire")
        else:
            self._specialite = specilities

    def en_dictio(self):
        return {"Nom": self.nom,
            "Prenom" : self.prenom,
            "Email":self.email,
            "Specialite" : self.specialite
            }
    
    
    @classmethod
    def de_dictio(cls, dicto):
        
        return cls(dicto.get("Nom"), dicto.get("Prenom"),dicto.get("Email"), dicto.get("Specialite"))
    
    def __str__(self):
        return super().__str__() + f"Spécialité : {self.specialite}"

        
class Matiere:

    def __init__(self, nomMat, code, credits):
        if not nomMat.strip() :
            raise PersonInvalidError("Veuillez saisir le champ nom correctement")
        else:
            self.nomMat = nomMat
        if not code :
            raise PersonInvalidError("Veuillez saisir un code valide")
        else:
            self._code = code
        if not isinstance(credits, float) or credits < 0:
            raise PersonInvalidError("Veuillez saisir un nombre réel positif")
        else:
            self._credits = credits
        self.notesMat = None # Les notes de l'étudiants et au debut pas de note dans chaque matière

    @property
    def code(self):
        return self._code
    @code.setter
    def code(self, code):
        if not code.strip():
            raise PersonInvalidError("Veuillez saisir le de la matière")
        self._code = code
    
    @property
    def credits(self):
        return self._credits
    @credits.setter
    def credits(self, coeff):
        if coeff < 0:
            raise PersonInvalidError("Crédits de la matière doit être positif")
        self._credits = coeff
    #Cette méthode va nous servir à sauvegarder les données dans un fichier json
    def en_dictio(self):
        return {
            "Nom de matiere":self.nomMat,
            "Code de matiere":self.code,
            "Credits":self.credits
        }
    #La méthode de classe de_dictio(dicto) permettra de récuppérer les données enregistrées dans le fichier json
    @classmethod
    def de_dictio(cls, dicto):
        return cls(dicto.get("Nom de matiere"), dicto.get("Code de matiere"), dicto.get("Credits"))

    def __str__(self):
        return f"Nom de Matière :{self.nomMat}\nCode de Matière :{self.code}\nCrédits de Matière : {self.credits}"