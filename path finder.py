from dataclasses import dataclass
from typing import Callable
from queue import Queue


#---------DATACLASSES-----------

LArray = list[list[int]]

@dataclass
class Location:
    xpos: int
    ypos: int

@dataclass
class Ground:
    name: str
    width: int
    height: int
    space: LArray
    wing: list[Location]
    worm: dict[Location,Location]

@dataclass
class Object:
    name: str
    where: Location

@dataclass
class Agent:
    name: str
    where: Location
    objects: list[Object]
    startAlt : int

Thing = Agent | Object
State = dict[str, Thing]

@dataclass
class World:
    ground : Ground
    state : State

class PlayGroundError(Exception):
    pass

class NoCookieProblemError(Exception):
    pass 

#---------VALIDAÇÕES-----------

def validateName(name:str)-> PlayGroundError | None:
    if len(name) == 0:    #Verifica se o nome tem pelo menos um caracter
        raise PlayGroundError("Name has to be more than zero characters!")
    
    for i in name:        #Verifica se o nome tem apenas caracteres alfanuméricos ou underscores
        if not (i.isalpha() or i.isdigit() or i == "_") :
            raise PlayGroundError("Name must only contain alphanumeric characters and underscores!")
                
def validateDims(height:int,width:int)-> PlayGroundError | None:
    if height <= 0 or width <= 0:   #Verifica se as dimensões são positivas
        raise PlayGroundError("Height and width must be higher than zero!")
    
def validateAlt(alt:int)-> PlayGroundError | None:
    if alt<0:       #Verifica se a altitude é maior ou igual a zero
        raise PlayGroundError("Altitude must be higher or equal to zero!")
    
def validateLoc(w: World, loc: Location) -> None:
    #Verifica se a location está dentro da matriz do mundo
    if not (0 <= loc.xpos < w.ground.width and 0 <= loc.ypos < w.ground.height):
        raise PlayGroundError("Invalid Location!")
 
def dif(x:int,y:int)->int:
    c:int = x-y             #Diferença de dois valores
    if x-y <0:
        c *= -1             #Modulo da diferença
    return c

def sumLocs(loc1:Location,loc2:Location)->Location:
    x = loc1.xpos + loc2.xpos   #/\ Soma das Locations
    y = loc1.ypos + loc2.ypos   #\/
    return Location(x,y)

def distLocs(loc1:Location,loc2:Location)->int:
    x = loc1.xpos - loc2.xpos   #/\ Distância entre as Locations
    y = loc1.ypos - loc2.ypos   #\/
    return abs(x) + abs(y)

def checkObjAlt(w:World,ag:Agent,loc:Location)->bool:

    #Verifica se a location está dentro da matriz do mundo
    if not (0 <= loc.xpos < w.ground.width and 0 <= loc.ypos < w.ground.height):
        return False

    nObj:int = len(w.state[ag.name].objects)    #Retorna o numero de objetos do agente                                           
    difAlt:int = dif(w.ground.space[loc.xpos][loc.ypos], ag.startAlt)   #Return o modulo da diferença entre                                              
                                                                        #   a alt inicial e a nova
    if nObj < difAlt:   #Verifica se o agente tem o nº de objetos suficientes
        return False
    else:
        return True

def copyState(s:State)->State:
    newS = State()  #Inicializa um novo state
    for key in s:
        cop = s[key]    #Abrevia a cópia de cada entrada do state input
        if type(cop) == Agent:
            #Faz uma cópia do agente no novo state
            newS[key] = Agent(cop.name,cop.where,cop.objects.copy(),cop.startAlt)   
        else:
            #Faz uma cópia do objeto no novo state
            newS[key] = Object(cop.name,cop.where)
    return newS

def sort_key(ob:Object)->str:
    return ob.name
#---------ENTIDADES-----------    

def newObject(name:str)->Object:
    validateName(name)                 #Valida o nome
    return Object(name,Location(0,0))

def newAgent(name:str)->Agent:
    validateName(name)                 #Valida o nome
    return Agent(name,Location(0,0), [], 0)

def newWorld(name:str,width:int,height:int)->World:
    validateName(name)                 #Valida o nome
    validateDims(width,height)         #Valida as dimensões
    matrix:list[list[int]] = []
    for i in range(0,width):
            column:list[int] = []      #Cria uma lista, que funciona como coluna da matriz
            for j in range(0,height):  
                column.append(0)       #Adiciona os zeros à coluna, de acordo com o numero de linhas da matriz
            matrix.append(column)      #Adiciona a coluna à matriz final
            column = []                #"Limpa" a coluna para que o processo se repita até obter a matriz WxH
    return World(Ground(name,width,height,matrix,[],{}),{})

#---------ALTERAÇÕES-----------

def setAltitude(w:World,loc:Location,width:int,height:int,alt:int)->None:
    validateDims(height,width)          #Valida as dimensões
    validateAlt(alt)                    #Valida a altitude
    validateLoc(w,loc)                  #Valida a location

    matrix:LArray = w.ground.space        #/\
    l:Location = loc                      #||  Abreviações
    wH:int = w.ground.height              #||    das propriedades
    wW:int = w.ground.width               #\/

    if (loc.xpos + width > wW) or (loc.ypos + height > wH): #Verifica se o retângulo está dentro da matriz
        raise PlayGroundError("Invalid Rectangle!")

    for j in range(height):
        for i in range(width):
                matrix[l.xpos + i][l.ypos + j] = alt    #Define a altitude a partir do ponto dado
                                                        # de acordo com as coordenadas dadas,
                                                        # sendo os primeiros parentes referentes à coordenada
                                                        # "x" e os segundos à coordenada "y"

def putThing(w:World,thing:Thing,loc:Location)->Thing:
    validateLoc(w,loc)                                       #Valida a location

    for i in w.state:                                        #Para cada key no dicionário state:
        if Location(loc.xpos,loc.ypos) == w.state[i].where:  #  1-Verifica se as coordenadas são iguais às loc
            raise PlayGroundError("Location already occupied!")
        
    if thing.name in w.state:         #Verifica se já existe uma thing com o nome dado
        raise PlayGroundError("Thing already with name:", thing.name)
    
    else:
        thing.where = loc                                    #Altera a localização da thing
        thing.startAlt = w.ground.space[loc.xpos][loc.ypos]  #Define a altitude inicial da thing para a atual
        w.state[thing.name] = thing                          #Introduz / Atualiza o dicionario state com a nova 
        return thing                                         # informação da thing

def moveAgent(w:World,ag:Agent,dir:str)->World|None:

    dir = dir.upper()                           #Coloca a string em maiúsculas
    if dir not in {"L","R","U","D"}:            #Verifica se a direção dada é valida
        raise PlayGroundError("Input Invalido")

              #Cria uma cópia do mundo para deixar o anterior imutavel
    move:tuple[int,int] = (0,0)     
    posDict = {}                        #/\
    posDict["L"] = Location(-1,0)       #||Inicializa um dicionário com as keys
    posDict["R"] = Location(1,0)        #||como possíveis direções, os seus values
    posDict["U"] = Location(0,1)        #||uma location correspondente ao seu movimento
    posDict["D"] = Location(0,-1)       #\/

    move = posDict[dir] #Regista o movimento a ser feito

    loc = sumLocs(w.state[ag.name].where,move)   #Soma as locations


    if not checkObjAlt(w,ag,loc): #Verifica a altura das próximas coordenadas
        return None



    if loc in w.ground.worm.values():                  #/\Verifica se a próxima location é uma wormhole
        loc = sumLocs(w.ground.worm[str(loc)],move)    #||Se for, a location passa a ser a soma da outra boca,
        if not checkObjAlt(w,ag,loc):                  #||mais o movimento da direçao dada no input
            return None                                #\/Verifica a altura das coordenadas finais

                                                                               
    #Validações
    occupied_locations = [state.where for state in w.state.values()]
    if loc not in w.ground.wing:      #Verifica se a location é uma common wing
        if loc in occupied_locations: #se não for, verifica se existe algo na loc desejada
            return None

        #Verifica se a localização está dentro da matriz do mundo
    if not (0 <= loc.xpos < w.ground.width and 0 <= loc.ypos < w.ground.height):
        return None
    
    def agentCopyState(s: State) -> State:
        newS = s.copy()  # Cópia do State para atualizar apenas o agent, pois foi o único que mudou
        newS[ag.name] = Agent(
            s[ag.name].name,
            loc,                # Altera a loc
            s[ag.name].objects.copy(),
            s[ag.name].startAlt
        )
        return newS

    newS = agentCopyState(w.state)
    return World(w.ground,newS)

def pickObject(w:World,ag:Agent,ob:Object)->World|None:
    
    altAg:int = w.ground.space[ag.where.xpos][ag.where.ypos]    #/\ Abreviação da altitude
    altOb:int = w.ground.space[ob.where.xpos][ob.where.ypos]    #\/  do agente e do objeto nas locs repect.

    if altAg != altOb:  #Verifica se as altitudes são iguais
        return None
    
    #Verifica se o agente está posicionado num dos quatro lados do objeto
    if dif(ag.where.xpos,ob.where.xpos) + dif(ag.where.ypos, ob.where.ypos) != 1:
        return None
    newState:State = copyState(w.state)                #Faz uma cópia do state
    newState[ag.name].objects.append(ob)         #Adiciona o objeto à lista de objetos do agente no novo mundo
    newState[ag.name].objects.sort(key=sort_key) #Organiza a lista de objetos, para evitar redundâncias
    del newState[ob.name]                        #Apaga o objeto do novo mundo
    return World(w.ground,newState)

Path = tuple[str,...]

def pathToWorlds(w:World,path:Path) -> list[World]:
    listWorlds:list[World] = [w,]   #Cria uma lista onde estarão todos os mundos relacionados às ações
    cW:World = World(w.ground,copyState(w.state))
    newW = None                     #Condição que definirá se o path é possivel ou não

    for i in path:
        quote:list[str] = i.split() #Separa as palavras da string dada
        cmd:str = quote[0]          #Identifica a primeira palavra como a ação
        ag:str = quote[1]           #Identifica a segunda palavra como o agente
        if len(quote) == 3:
            ob = quote[2]           #Se existir, a terceira palavra é o objeto
            if ob not in cW.state:  #Verifica se o objeto existe
                raise PlayGroundError("Invalid Object")
            
        if ag not in cW.state:      #Verifica se o agente existe
            raise PlayGroundError("Invalid Agent")
        
        if cmd in ["U","L","D","R"]:                #Verifica se a ação é um movimento do agente
            newW = moveAgent(cW,cW.state[ag],cmd)   #Num novo mundo, move o agente de acordo com a ação

        elif cmd == "P":                                      #Verifica se a ação é apanhar um objeto
            newW = pickObject(cW,cW.state[ag],cW.state[ob])   #Num novo mundo, o agente apanha o objeto

        else:
            raise PlayGroundError("Unknown Command!")   #Se nenhuma das ações acontecer, o comando é inválido
            
        if newW == None: #Se a ação for impossível, então o mundo será None, como definido nas funções
            raise PlayGroundError("Impossible action!")
        
        else:                           #Se as ações tiverem sucesso:
            listWorlds.append(newW)     #1-Adiciona o novo mundo à lista dos mundos
            cW = newW                   #2-O próximo mundo de referência passa a ser o alterado,
                                        #   para que o loop continue de forma sequencial
    return listWorlds

def nextWorlds(w: World) -> list[tuple[str, World]]:
    nextW:list[tuple[str,World]] = [] #Inicializa uma lista de tuplos de mundos e strings

    #Cria listas para armazenar os objetos e agentes do estado atual
    agents:list[Agent] = [thing for thing, obj in w.state.items() if isinstance(obj, Agent)]
    objects:list[Object] = [thing for thing, obj in w.state.items() if isinstance(obj, Object)]

    #Cria uma lista de tuplos, com uma ação (string ou objeto) associada a uma função
    actions:list[tuple[str,function]] = [("U", moveAgent), ("L", moveAgent), \
                                         ("D", moveAgent), ("R", moveAgent)]
    actions += [(w.state[ob], pickObject) for ob in objects]


    for ag in agents:                               #Para cada agente
        for action, func in actions:                #E para cada possível ação
            newW = func(w, w.state[ag], action)     #É criado um novo mundo associado a essa ação
            if newW:                                #Se o mundo for possível:
                if func == moveAgent:               #Se a funçáo associada for um movimento
                    s:str = action + " " + ag           #É criada uma string de acordo com o movimento
                else:                               #Se for pickObject
                    s:str = "P " + ag + " " + action.name #A string está de acordo com o objeto
                nextW.append((s, newW))             #No final, o tuplo string,mundo, é adicionada à lista 

    return nextW

def findGoal(w:World, goal:Callable[[State],bool])->Path:
    tovisit:Queue[tuple[Path,State,str]] = Queue()  #/\
    visiteds: set[str] = set([])                    #||São incializados uma queue e dois sets
    tovisits: set[str] = set([])                    #\/
    
    def keyy(s:State)->str:
        k = ""
        for i in s.values():
            k += i.name + str(i.where)  #Armazena as partes únicas de um state
        return str(k)

    tovisit.put(((),w.state,keyy(w.state)))      #O state inicial é colocado na queue 
    while not tovisit.empty():
        (path,stateToVisit,nk) = tovisit.get()   #Retira-se o primeiro elemento da queue
        tovisits.discard(nk)                     #A sua chave é retirada do set tovisit
        if goal(stateToVisit):                   #Se o estado for o objetivo, retorna-se o path 
            return path
        visiteds.add(nk)                         #Adiciona-se a chave aos visitados

        #Para cada ação e mundo que a função nextWorlds retornar:
        for (act,newWorld) in nextWorlds(World(w.ground,stateToVisit)):
            nwk = keyy(newWorld.state)                        #É criada uma chave para esse estado
            if nwk not in visiteds and nwk not in tovisits:   #Se for um estado novo:
                tovisits.add(nwk)                             #A chave é adicionada aos por visitar
                tovisit.put((path+(act,),newWorld.state,nwk)) #E o tuplo acerca do path até ao estado,
    raise PlayGroundError                                     #o estado e a sua chave são adicionadas à queue

def setComWing(w:World,loc:Location,width:int,height:int)->None:
    validateDims(height,width)          #Valida as dimensões
    validateLoc(w,loc)                  #Valida a location

    wH:int = w.ground.height 
    wW:int = w.ground.width             

    if (loc.xpos + width > wW) or (loc.ypos + height > wH): #Verifica se o retângulo está dentro da matriz
        raise PlayGroundError("Invalid Rectangle!")

    newLoc = loc
    for j in range(0,height):
        newLoc.ypos = loc.ypos + j                          #Define um int referente às colunas das alas coms
        for i in range(0,width):                            
            newLoc = Location(loc.xpos + i,loc.ypos)  
            w.ground.wing.append(newLoc)                    #Define uma location com as coordenadas da ala
            newLoc = loc                                    #Adiciona essa loc à lista wings
                                                            #Limpa a location para recomeçar o processo

def calcSurrounding(loc:Location)->list[Location]:
    surr = []
    #Calcula todas as locations que estão a <= 2 blocos de distância da location dada
    for i in range(-2,3):
        for j in range(-2,3):
            surr.append(str(Location(loc.xpos+i,loc.ypos+j)))
    return surr

def setWormhole(w:World,loc1:Location,loc2:Location)->None:
    validateLoc(w,loc1) #Valida a boca 1 (entrada/saída do wormhole)
    validateLoc(w,loc2) #Valida a boca 2

    #Calcula as diferenças entre as coordenadas das bocas
    a:int = dif(loc1.xpos,loc2.xpos)
    b:int = dif(loc1.ypos,loc2.ypos)

    #Confirma se as posições já estão ocupadas
    for thing in w.state:
        if (loc1 or loc2) == w.state[thing].where:
            raise PlayGroundError("Localização ocupada!")
    
    #Calcula as coordenadas à volta das bocas
    surr1:list[Location] = calcSurrounding(loc1)
    surr2:list[Location] = calcSurrounding(loc2)

    #Verifica se existe algum wormhole à volta das bocas
    for worm in w.ground.worm:
        if worm in surr1 or worm in surr2:
            raise PlayGroundError("Localização ocupada por wormhole!")

    #Se os wormholes estiverem a 2 blocos de distância um do outro, dá erro
    if a < 3 and b < 3 :
        raise PlayGroundError("Localizações muito próximas!")

    #Atualiza o dicionário dos wormholes do mundo
    w.ground.worm[str(loc1)] = loc2
    w.ground.worm[str(loc2)] = loc1

def getInfoCM(w:World) -> tuple[str,int,int,set]:
    numOb:int = 0     #Inicializa o número de objetos do mundo
    numAg:int = 0     #Inicializa o número de agentes do mundo
    ag_name:str = ""  #Inicializa uma string para o nome de um agente
    agSet:set[Agent] = set() #Inicializa um set para armazenar o conjunto de agentes
    obSet:set[Object] = set() #Inicializa um set para armazenar o conjunto de objetos
    for thing in w.state:
        if type(w.state[thing]) == Agent:
            numAg += 1          #Faz uma contagem dos agentes
            ag_name = thing     #Adiciona-os ao set
            agSet.add(thing)
        if type(w.state[thing]) == Object:
            obSet.add(thing)    #Adiciona os objetos ao set
            numOb += 1          #Faz uma contagem deles

    return (ag_name,numAg,numOb,agSet,obSet)

def validCookieMonster(w:World) -> bool:
    ag_name,numAg,numOb,obList,_ = getInfoCM(w)

    #Verifica se existe apenas um agente
    if (numAg != 1):
        raise NoCookieProblemError("Para o Cookie Monster Problem, deve existir apenas 1 agente")
    
    #Verifica se existem entre 1 a 10 objetos
    if not (1 <= numOb <= 10):
        raise NoCookieProblemError("Para o Cookie Monster Problem, devem exister entre 1 e 10 objetos")
    
    #Verifica se o mundo ultrapassa as 400 células
    if w.ground.width * w.ground.height > 400:
        raise NoCookieProblemError("A dimensão não deve exceder 400 células para o CookieMonsterProblem")
    return True

def findCookies(w:World) -> Path:
    validCookieMonster(w)
    ag_name,numAg,numOb,_,obSet = getInfoCM(w)

    def cookieNextWorlds(w: World) -> list[tuple[str, World]]:

        #   Esta função faz o mesmo que a função nextWorlds
        #   mas, para que a computação seja mais eficiente,
        #   assim que o agente está ao lado de uma cookie,
        #   este apanha-a imediatamente e evita criar estados
        #   desnecessários.

        nextW = []
        objects = [thing for thing, obj in w.state.items() if isinstance(obj, Object)]

        actions = [("U", moveAgent), ("L", moveAgent), ("D", moveAgent), ("R", moveAgent)]
        actions += [(w.state[ob], pickObject) for ob in objects]

        for action, func in actions:
            newW = func(w, w.state[ag_name], action)
            if newW:
                if func == pickObject:                      #Aqui está a diferença, pois
                    s = "P " + ag_name + " " + action.name  #se a action for pickObject,
                    return([(s,newW)])                      #é instantaneamente retornada.
                else:
                    s = action + " " + ag_name
                nextW.append((s, newW))

        return nextW

    def keyy(s:State)->str:
        k = ""
        #Tal como a outra keyy, a função retira apenas o que é importante do estado
        for i in s[ag_name].objects:    
            k += i.name + " "           
        return (k, ((s[ag_name].where.xpos,s[ag_name].where.ypos)))
    

    #Esta função é muito semelhante à findGoal, sendo que
    #as diferenças sáo a maneira de como as chaves estão ordenadas,
    #nem todos os mundos são explorados, e o objetivo é que no state
    #já só exista o cookie monster, que implica que já não há cookies em campo

    tovisit:Queue[tuple[Path,State,str]] = Queue()
    visiteds: set[str] = set([])
    tovisits: set[str] = set([])
    tovisit.put(((),w.state,keyy(w.state)))
    while not tovisit.empty():
        (path,stateToVisit,nk) = tovisit.get()
        tovisits.discard(nk)
        if len(stateToVisit.keys())==1: #Aqui está a diferença
            return path
        visiteds.add(nk)
        for (act,newWorld) in cookieNextWorlds(World(w.ground,stateToVisit)):
            nwk = keyy(newWorld.state)
            if nwk not in visiteds and nwk not in tovisits:
                tovisits.add(nwk)
                tovisit.put((path+(act,),newWorld.state,nwk))
    raise PlayGroundError 


def isRect(w:World)->bool:
    wings = w.ground.wing.sort(key = sort_key)  #Organiza as common wings para comparação
    cols = set()    #Inicializa dois sets
    lins = set()


    for loc in w.ground.wing:
        col, lin = loc.xpos, loc.ypos   
        cols.add(col)       #Armazena os valores das colunas
        lins.add(lin)       #Armazena os valores das linhas

    compWings = []      #Inicializa uma lista para comparar ao set original
    for col in cols:
        for lin in lins:
            compWings.append(Location(lin,col)) #Cria coordenadas que formam um retângulo 
                                                #de acordo com os valores dados
    
    compWings = compWings.sort(key = sort_key)  #Organiza a lista

    return compWings == wings   #Return ao bool a cerca da wing ser retangular

def validateWGP(w:World):
    ag_name,numAg,numOb,obList,_ = getInfoCM(w)

    #Verifica se existem entre 1 a 10 agentes
    if not (1 <= numAg <= 10):
        raise NoCookieProblemError("Para o Wizards Gathering Problem, deve existir entre 1 a 10 agentes")
    
    #Verifica se não existem objetos
    if numOb != 0:
        raise NoCookieProblemError("Para o Wizards Gathering Problem, não podem existir objetos")
    
    #Verifica se a common wing é retangular
    if isRect == False:
        raise PlayGroundError("Deve existir apenas uma ala comum")
    
    #Verifica se existem mais do que 400 células
    if w.ground.width * w.ground.height > 400:
        raise NoCookieProblemError("A dimensão não deve exceder 400 células para o Wizards GatheringProblem")
    return True

def magicNextWorlds(w:World,ag:Agent)->list[tuple[str, World]]:
    nextW:list[tuple[str,World]] = []

    #Esta função é uma versão simplificada do nextWorlds,
    #pois para o wizardGatherProblem, não é necessário apanhar objetos,
    #e como tratarei da função individualmente para cada agente,
    #adicionei um input que fará com que apenas o mundo do agente
    #seja explorado, evitando computações desnecessárias

    actions = ["U","D","L","R"]

    for action in actions:                              #/\
        try:                                            #||
            newW = moveAgent(w, w.state[ag], action)    #||Aqui simplesmente são armazenados os strings,
            if newW:                                    #||e os seus movimentos correspondentes a um wizard,
                s = action + " " + ag                   #||para serem utilizados na gatherWizard
                nextW.append((s, newW))                 #\/
        except:
            continue

    return nextW

def gatherWizards(w:World)->Path:

    validateWGP(w)
    _, numAg, _, agSet, _ = getInfoCM(w)

    def soloWorld(w:World,wiz:Agent)->State:
        #Esta função cria um mundo com o ground igual ao original,
        #mas o estado possui apenas o wizard escolhido

        newState:State = {}
        newState[wiz] = w.state[wiz]
        return World(w.ground,newState)
        
    def keyy(s:State)->str:
        k = ""
        #Tal como as outras keyys, a função retira apenas o que é importante do estado
        for i in s:
            k += i + str(s[i].where)
        return k
    
    bestPath:tuple[Path] = () #Um tuple de paths é inicializado

    while len(agSet) > 0: 
        ag = agSet.pop()    #Um wizard é escolhido

        currWorld:World = soloWorld(w,ag) #O seu mundo solitário é criado
        currState:State = currWorld.state

        def g(s:State)->bool:
            #Um goal onde o wizard está numa ala comum é criado
            return s[ag].where in w.ground.wing
        
        tovisit:Queue[tuple[Path,State,str]] = Queue()  #/\
        visiteds: set[str] = set([])                    #||São incializados uma queue e dois sets
        tovisits: set[str] = set([])                    #\/

        tovisit.put(((),currState,keyy(currState)))     #O state inicial é colocado na queue
        while not tovisit.empty():
            (path,stateToVisit,nk) = tovisit.get()      #Retira-se o primeiro elemento da queue
            tovisits.discard(nk)                        #A sua chave é retirada do set tovisit
            found:bool = False                               #É inicializado um bool
            if g(stateToVisit):                         #Se o goal tiver sido atingido:
                bestPath += (path,)                     #O path é armazenado no tuplo
                found = True                            #O bool passa a True
                if not agSet:                           #Se já não existirem mais agentes:
                    sortPath = sorted(bestPath, key = len)#O tuple é organizado para evitar conflitos
                    finalPath = ()                      #Inicializa um path final
                    for pth in sortPath:                
                        finalPath += pth                #Transforma o path dos paths num só
                    return finalPath                    #Retorna-o
                break                                   #Passa para o próximo wizard
            visiteds.add(nk)                            #Adiciona-se a chave aos visitados

            #Para cada ação e mundo que a função nextWorlds retornar:
            for (act,newWorld) in magicNextWorlds(World(w.ground,stateToVisit),ag):
                nwk = keyy(newWorld.state)                          #É criada uma chave para esse estado
                if nwk not in visiteds and nwk not in tovisits:     #Se for um estado novo:
                    tovisits.add(nwk)                               #A chave é adicionada aos por visitar
                    tovisit.put((path+(act,),newWorld.state,nwk))   #E o tuplo acerca do path até ao estado,
                                                                    #o estado e a sua chave são adicionadas
                                                                    #à queue
        if not found:  #Se nenhum caminho for encontrado para um wizard, levanta-se o erro PlayGroundError
            raise PlayGroundError("Nenhum caminho foi encontrado para este wizard")
    raise PlayGroundError("Nenhum caminho foi encontrado.")