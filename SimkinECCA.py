class SimkinECCAp2compiler(object):

    def load_recipes(self):
        recipe_l = 64
        with open('data\\SimkinECCA.txt') as f:
            rows=f.read().split("\n")
            for row in rows:
                #print (row)
                sections = row.split("--")
                if sections[0]!="":
                    recipe_l += 1
                    while chr(recipe_l) in '':
                        recipe_l += 1
                    name = sections[2].strip()
                    self.name2l[name] = chr(recipe_l)
                    self.l2name[chr(recipe_l)] = name
                    self.recipes[name] = (sections[0].strip(),sections[1].strip())
                    if chr(recipe_l)=="Z":
                        recipe_l = 96

    def pack_letters(self, str):
        last_ch = ""
        last_cnt = 0
        res = ""
        #print(f"packing letters {str}")
        for ch in str:
            if ch==last_ch:
                last_cnt += 1
            else:
                if last_cnt>0:
                    res += last_ch
                if last_cnt>2:
                    res += f"*{last_cnt}"
                elif last_cnt==2:
                    res += last_ch
                last_cnt = 1
                last_ch = ch
        if last_cnt>0:
            res += last_ch
        if last_cnt>2:
            res += f"*{last_cnt}"
        elif last_cnt==2:
            res += last_ch
        return res

    # add delay component to recipes and
    # do Bellman Ford on recipes to calculate optimal movement
    def make_move_table(self):
        movekeys = []
        plusMove, plusEff, minusMove, minusEff = "",0,"",0
        for recipekey in self.recipes:
            recipe = self.recipes[recipekey][0].split(" ")
            info = self.recipes[recipekey][1].split(";") # works only for 270 degree recipes
            sg = int(info[0])
            delay = -120*sg
            if recipe[0][0]=="+": # the only not synced recipe
                delay += int(recipe[0][1:])
                self.recipes[recipekey]=(self.recipes[recipekey][0],self.recipes[recipekey][1],delay,sg)
            elif recipe[0][0]=="[":
                for td_i in range(1,len(recipe)):
                    if recipe[td_i][0]=="(":
                        delay+=int(recipe[td_i][1:-1])
                    elif recipe[td_i][0]=="[":
                        #synchronization not included in delay info
                        #but only allows inserting +8X ... should be preceded by (A) matching the [b] rounding
                        delay = delay #syntax trash
                    else:
                        delay+=int(recipe[td_i])
                self.recipes[recipekey]=(self.recipes[recipekey][0],self.recipes[recipekey][1],delay,sg)
            if len(info)==1:
                movekeys.append(recipekey)
                if delay>plusEff:
                    plusEff=delay
                    plusMove=self.name2l[recipekey]
                if delay<minusEff:
                    minusEff=delay
                    minusMove=self.name2l[recipekey]

        if plusEff != 1:
            print(f"Expected +1 be the only plus move! {plusEff}")
        if minusEff != -150:
            print(f"Expected -150 be the best minus move! {minusEff}")
        #print(f"long range best moves {plusMove}={self.l2name[plusMove]} {minusMove}={self.l2name[minusMove]}")

        #BellmanFord
        for i in range(8):
            # changing the collision timeposition by 0
            self.m[f"[{i}]_0"]=("", 0, 0)
        plusPeriod,minusPeriod=8,-144
        maxPlus,minMinus=1+plusPeriod,-1+minusPeriod # -150 for faster stabilisation
        toFindPeriod = True
        orig_moves = [k for k in movekeys]
        #print ("table computation starts")
        progress = True
        def updateIfBetter(key, move, cost, sgliders):
            if (not key in self.m) or (self.m[key][1] > cost):
                self.m[key] = (move, cost, sgliders)
                return True
            elif self.m[key][1] == cost:
                #we prefere plus moves at the end
                for i in range(1,len(self.m[key][0])):
                    if i>len(move):
                        break
                    lo = self.m[key][0][-i]
                    ln = move[-i]
                    if lo!=ln:
                        if ln==plusMove:
                            #print(f"A-tail better {self.pack_letters(move)} then {self.pack_letters(self.m[key][0])} i,lo,ln:{i},{lo},{ln}")
                            self.m[key] = (move, cost, sgliders)
                        return ln==plusMove
            return False

        while toFindPeriod:
            progress = True
            #print ("Finding period")
            while progress:
                progress = False
                old_moves = [k for k in self.m]
                #print ("Doing progress")
                for edge in orig_moves:
                    erecipe = self.recipes[edge][0].split(" ")
                    edge_str = self.name2l[edge]
                    sg = self.recipes[edge][3]
                    delay = self.recipes[edge][2]
                    ecost = 120*sg + delay # delay has 120*sg subtracted
                    #print(f"edge {edge} '{edge_str}' {delay} {ecost}")
                    if erecipe[0][0]=="+":
                        for src_vertex in old_moves:
                            src = src_vertex.split("_")
                            pos = int(src[1])+delay
                            if pos<=maxPlus:
                                key = f"{src[0]}_{pos}"
                                sgliders = self.m[src_vertex][2] + sg
                                cost = self.m[src_vertex][1] + ecost
                                move = self.m[src_vertex][0] + edge_str
                                new = updateIfBetter(key, move, cost, sgliders)
                                if not progress and new:
                                #if new:
                                    #print (f"progress moves[{key}]=({self.pack_letters(move)}, {cost})")
                                    progress = True
                    else:
                        sync = int(erecipe[0][1:-1])
                        for src_vertex in old_moves:
                            src = src_vertex.split("_")
                            vpos = int(src[0][1:-1])+int(src[1])
                            if vpos % 8 == sync:
                                pos = int(src[1])+delay
                                if pos>=minMinus-150:
                                    key = f"{src[0]}_{pos}"
                                    sgliders = self.m[src_vertex][2] + sg
                                    cost = self.m[src_vertex][1] + ecost
                                    move = self.m[src_vertex][0] + edge_str
                                    new = updateIfBetter(key, move, cost, sgliders)
                                    if not progress and new:
                                    #if new:
                                        #print (f"progress moves[{key}]=({self.pack_letters(move)}, {cost})")
                                        progress = True
            for n in range(minMinus,maxPlus+1):
                row = f"_{n}"
                for s in range(8):
                    key = f"[{s}]_{n}"
                    if key in self.m:
                        row += f" {self.pack_letters(self.m[key][0])}({self.m[key][1]},{self.m[key][2]})"
                    else:
                        row += " ?"
                #print(row)
            toFindPeriod = False
            for n in range(maxPlus,maxPlus-plusPeriod-1,-1):
                if toFindPeriod:
                    break
                for s in range(8):
                    toFindPeriod = True
                    key = f"[{s}]_{n}"
                    if key in self.m:
                        if (self.m[key][0].find(plusMove*8)>=0):
                            toFindPeriod = False
                    if toFindPeriod:
                        maxPlus = n + plusPeriod + 1
                        #print (f"maxPlus changed to {n}+{plusPeriod+1}={maxPlus}")
                        break
            toFindPlus = toFindPeriod
            toFindPeriod = False
            for n in range(minMinus,minMinus-minusPeriod+1):
                if toFindPeriod:
                    break
                for s in range(8):
                    toFindPeriod = True
                    key = f"[{s}]_{n}"
                    if key in self.m:
                        if (self.m[key][0].find(minusMove+plusMove*6)>=0):
                            toFindPeriod = False
                    if toFindPeriod:
                        minMinus = n + minusPeriod - 1
                        #print (f"minMinus changed to {n}+{minusPeriod-1}={minMinus}")
                        break
            toFindPeriod = toFindPeriod or toFindPlus
            #toFindPeriod = toFindPlus
        all_moves = [k for k in self.m]
        for k in all_moves:
            pos = int(k.split("_")[1])
            if (pos<minMinus) or (pos>maxPlus):
                del self.m[k]
        self.mMinMinus = minMinus
        self.mMaxPlus = maxPlus
        self.mMinusPeriod = minusPeriod
        self.mPlusPeriod = plusPeriod
        self.mMinus = minusMove
        self.mPlus = plusMove

        #print ("get_move table:")
        #for n in range(minMinus-10,maxPlus+11):
        #    row = f"_{n}"
        #    for s in range(8):
        #        move = self.get_move(s,n)
        #        row += f" {self.pack_letters(move[0])}({move[1]},{move[2]})"
        #    print(row)

    #let us make table of optpimal single emissions. The problem is we do not know the continuation and the total cost depends on the followup.
    #fortunately for the same number of used simkin gliders the recipe able to finish in shorter time (able to do earlier collision)
    #is definitely better (it can delay the followup to match the other)
    #so we can store the best recipes for each number of destroyed simkin gliders
    #the best recipe using the minimal number of simkin gliders should be stored, (followup with increased lane)
    #but for recipes using more simkin gliders (followup with decreased lane), they should be compared to smaller number
    #of simkin gliders followed by a "B/C/D" move. If they are dominated, there is no need to store them.

    def x_is_dominated(self, sync,muster,questioned):
        #print(f"dom [{sync}],({self.pack_letters(muster[0])},{muster[1]},{muster[2]}),({self.pack_letters(questioned[0])},{questioned[1]},{questioned[2]})")
        if muster[2]>questioned[2]: #actually we would not ask
            return False
        elif muster[2]==questioned[2]: #actually we would not ask either
            return muster[1]<=questioned[1]
        else:
            dist = questioned[1]-muster[1] - 120*(questioned[2]-muster[2])
            move = self.get_move((sync+muster[1])%8,dist)
            #print (f"is {(self.pack_letters(muster[0]),muster[1],muster[2])} dominating {(self.pack_letters(questioned[0]),questioned[1],questioned[2])} ... dist{dist} {move[1]}+{muster[1]}={move[1]+muster[1]}")
            return move[1]+muster[1]<=questioned[1]

    def x_updateIfBetter(self, key, move, cost, sgliders):
        #print(f"uib {key},{self.pack_letters(move)},{cost},{sgliders}")
        cur_moveitem = (move, cost, sgliders)
        if (not key in self.x):
            self.x[key]=[cur_moveitem]
            return True
        inserted, try_insert = False, True
        for r in range(len(self.x[key])):
            if try_insert:
                if self.x[key][r][2] > cur_moveitem[2]:
                    cur_moveitem, self.x[key][r], inserted = self.x[key][r], cur_moveitem, True
                elif self.x[key][r][2] == cur_moveitem[2]:
                    if self.x[key][r][1] > cur_moveitem[1]:
                        self.x[key][r], inserted, try_insert = cur_moveitem, True, False
                    else:
                        return False

        if try_insert:
            if not self.x_is_dominated(int(key[1]),self.x[key][-1], cur_moveitem):
                self.x[key].append(cur_moveitem)
                inserted = True
        if inserted:
            #print (f"recheck {range(1,len(self.x[key]))}")
            i=1
            while i<len(self.x[key]):
                if self.x_is_dominated(int(key[1]),self.x[key][-i-1],self.x[key][-i]):
                    #print (f"removing dominated {self.x[key][-i]}, leaving {self.x[key][-i-1]}")
                    del self.x[key][-i]
                    if i>1:
                        i-=1
                else:
                    i+=1
        return inserted

    def init_x_table(self):
        #TODO block emissions (with dir="_")
        for recipekey in self.recipes:
            info = self.recipes[recipekey][1].split(";") # works only for 270 degree recipes
            if len(info)==2 and (info[1][0]=="l" or info[1][0]=="r"): #single glider emissions
                ginfo = info[1].split(",")
                phase = "eo"[int(ginfo[0][1:])%2]
                dir  = {"l":"L","r":"R"}[info[1][0]]
                lane = int(ginfo[1])
                sync = int(self.recipes[recipekey][0][1])
                sg = self.recipes[recipekey][3]
                cost = self.recipes[recipekey][2]+120*sg # delay has 120*sg subtracted
                self.x_updateIfBetter(f"[{sync}]_{phase}{dir}{lane}",self.name2l[recipekey],cost,sg)
                self.x_updateIfBetter(f"[{sync}]_b{dir}{lane}",self.name2l[recipekey],cost,sg)
            if len(info)==2 and (info[1][0]=="b"): #single block emissions
                binfo = info[1].split(",")
                phasedir = "l_" if binfo[0][1]=="-" else "r_"
                lane = int(binfo[1])
                sync = int(self.recipes[recipekey][0][1])
                sg = self.recipes[recipekey][3]
                cost = self.recipes[recipekey][2]+120*sg # delay has 120*sg subtracted
                print (f"block move [sync]lane,cost,sg:[{sync}]{lane},{cost},{sg}")
                self.x_updateIfBetter(f"[{sync}]_{phasedir}{lane}",self.name2l[recipekey],cost,sg)
                self.x_updateIfBetter(f"[{sync}]_{phasedir}{lane+1}",self.name2l[recipekey],cost,sg)
                # we want the target be in close proximity of determined position, it is rarely used and position easily debugged (we use just one color of block)
            if len(info)==2 and ord(info[1][0])>=ord("A") and ord(info[1][0])<=ord("Z"):
                xinfo = info[1].split(",")
                phasedir = f"{xinfo[0]}_"[0:2]
                lane = int(xinfo[1])
                sync = int(self.recipes[recipekey][0][1])
                sg = self.recipes[recipekey][3]
                cost = self.recipes[recipekey][2]+120*sg # delay has 120*sg subtracted
                print (f"extra move {phasedir} [sync]lane,cost,sg:[{sync}]{lane},{cost},{sg}")
                self.x_updateIfBetter(f"[{sync}]_{phasedir}{lane}",self.name2l[recipekey],cost,sg)
                self.x_updateIfBetter(f"[{sync}]_{phasedir}{lane+1}",self.name2l[recipekey],cost,sg)
                self.extras.append(xinfo[0])
                # we want the target be in close proximity of determined position, it is rarely used and position easily debugged (we use just one color of it)
                # expecting p1 so far

    def make_x_table(self):

        #print ("table computation starts")
        def lane_recipes(lane,phasedir):
            #print (f"lane {lane}")
            for omove in orig_moves:
                #print(omove)
                os=int(omove[1])
                opd=omove[4:6]
                olane=int(omove[6:])
                shift = lane-olane
                if shift%2 == 0 and opd==phasedir:
                    for oinfo in self.x[omove]:
                        for s in range(8):
                            minfo = self.get_move(s,os-s+4*shift)
                            self.x_updateIfBetter(f"{[s]}_{opd}{lane}",minfo[0]+oinfo[0],minfo[1]+oinfo[1],minfo[2]+oinfo[2])

        def print_xtable(phasedir,minM,maxP):
            print (f"x_table {phasedir}({minM},{maxP})")
            for n in range(minM,maxP+1):
                row = f"_{phasedir}{n}"
                for s in range(8):
                    key = f"[{s}]_{phasedir}{n}"
                    if key in self.x:
                        alt = ""
                        for xmove in self.x[key]:
                            alt += f",{self.pack_letters(xmove[0])}({xmove[1]},{xmove[2]})"
                        row += " "+alt[1:]
                    else:
                        row += " ?"
                print(row)

        self.xPlusPeriod,self.xMinusPeriod=2,-36
        orig_moves = [k for k in self.x]
        maxmin={}
        self.xMinMinus={}
        self.xMaxPlus={}
        #print(f"orig_moves {orig_moves}")

        for omove in orig_moves:
            maxmin[omove[4:6]]=True

        for phasedir in maxmin:
            toFindPeriod = True
            maxPlus,minMinus,prevMaxPlus,prevMinMinus = self.mMaxPlus//4,self.mMinMinus//4,-1,0
            while toFindPeriod:
                for lane in range(prevMaxPlus+1,maxPlus+1):
                     lane_recipes(lane,phasedir)
                for lane in range(prevMinMinus-1,minMinus-1,-1):
                     lane_recipes(lane,phasedir)

                #print_xtable(phasedir,minMinus,maxPlus)
                prevMinMinus,prevMaxPlus = minMinus,maxPlus

                toFindPeriod = False
                for n in range(maxPlus,maxPlus-self.xPlusPeriod-1,-1):
                    if toFindPeriod:
                        break
                    for s in range(8):
                        if toFindPeriod:
                            break
                        toFindPeriod = True
                        key = f"[{s}]_{phasedir}{n}"
                        if key in self.x:
                            toFindPeriod = False
                            for option in self.x[key]:
                                if (option[0].find(self.mPlus*8)<0):
                                    toFindPeriod = True
                        if toFindPeriod:
                            maxPlus = n + self.xPlusPeriod + 1
                            print (f"maxPlus changed to {n}({s}{phasedir})+{self.xPlusPeriod+1}={maxPlus}")
                            break
                toFindPlus = toFindPeriod
                toFindPeriod = False
                for n in range(minMinus,minMinus-self.xMinusPeriod+1):
                    if toFindPeriod:
                        break
                    for s in range(8):
                        if toFindPeriod:
                            break
                        toFindPeriod = True
                        key = f"[{s}]_{phasedir}{n}"
                        if key in self.x:
                            toFindPeriod = False
                            for option in self.x[key]:
                                if (option[0].find(self.mMinus+self.mPlus*6)<0):
                                    toFindPeriod = True
                        if toFindPeriod:
                            minMinus = n + self.xMinusPeriod - 1
                            print (f"minMinus changed to {n}({s}{phasedir})+{self.xMinusPeriod-1}={minMinus}")
                            break
                toFindPeriod = toFindPeriod or toFindPlus
                #toFindPeriod = toFindPlus

                self.xMinMinus[phasedir] = minMinus
                self.xMaxPlus[phasedir] = maxPlus

        #print ("get_xoptions tables:")
        #for phasedir in maxmin:
        #    for n in range(self.xMinMinus[phasedir]-10,self.xMaxPlus[phasedir]+11):
        #        row = f"{phasedir}_{n}"
        #        for s in range(8):
        #            alt = ""
        #            for xmove in self.get_xoptions(s,phasedir,n):
        #                alt += f",{self.pack_letters(xmove[0])}({xmove[1]},{xmove[2]})"
        #            row += " "+alt[1:]
        #        print(row)

    # let us do not consider building and destroying the simkin gun and expecting the recipe contain lanes not interacting with the simkin gun
    # do not use anchor moves and their destroyal at the first try
    # I am adding r direction, I really do not know how should I combine it with left direction.
    # I am copy pasting the code, but this would be terrible for maintainance ... :(
    def __init__(self, initial_direction='L'):

        self.direction = initial_direction # 'L'/'R' left/right outputing specified gliders
        self.recipes = {} # imported base recipes "{name}"->(exttimedeltas, description, delay, sgliders) -- delay, sgliders added by make_move_table
        self.m = {} # arm moves "[{sync}]_{delta}"->(letterstring, cost, sgliders)
        self.x = {} # single emissions which could be optimal "[{sync}]_{phasedir}{lanedist of correct parity}"->[(letterstring, cost, sgliders)]
        # delay = cost - 120*sgliders ... (change of cur)
        # the m,l would be formulated in recipe names as the "possibly optimal" recipes would be after some preperiod periodic with respect to both 
        #increasing/decreasing lane distances, the recipes would be tabulated till the period appears and function replaying to requests in the periodic portion would be answered
        #using a finite portion of the table. We know the most efficient move considering self.cur decrease would be "m2", so when m2 m2 apears in the recipe, we expect we are already
        #in the cycle. If it happened for 144 units (the move size) we are in the periodic portion of the function
        #synchronization wait would be on the other end of the table.
        #self.[X].minindex, self.[X].maxindex for X in "m", "l" would be used by the tablereading function.
        self.l2name = {} # translation from compact form to original names
        self.name2l = {}  # translation from original names to compact form
        # names2exttimedeltas transation to recipe including (a)[b]+c operands
        # jointimedeltas transation to recipe possibly including [b]+c only on start and (a) only on both ends
        self.load_recipes()
        self.make_move_table()
        self.extras=[]
        self.init_x_table() # both glider emissions left and block emissions left/right (block emission is determined div2 ... color is fixed)
        self.make_x_table() # computes from -infty to +infty (periodic function with a preperiod xMinMinus[phasedir],xMinusPeriod,xMaxPlus[phasedir],xPlusPeriod computed)
        self.recipes['build']=["[0] 126 102 100 195 90 91 95 98 105 90 101 141 94 159 92 146 99 90 152 139 144 92 161 131 116 101 114 111 112 93 127 98 102 114 107 157 90 90 90 91 91 243 113 139 108 95 127 121 99 257 144 94 218 148 226 111 119 100 (90)"]
        self.name2l['build']='='
        self.l2name['=']='build'
        self.recipes['clean_block']=["[2] 91 138 289 221 (90)"]
        self.name2l['clean_block']='<'
        self.l2name['<']='clean_block'
        self.recipes['clean']=["[2] 91 138 201 221 216 138 125 (90)"]
        self.name2l['clean']='\\'
        self.l2name['\\']='clean'

        self.prev_goptions = [] # used for combined emissions
        self.subresults = [""]
        #Following structures are "doubled", second version corresponds to switched o<>e phases on input % means we could use results from the other branch as well ... (current pattern is p1)
        self.cur = [0,0] # position of the collision of the simking glider with gliders sent at next_available_tick would happen in "1/8 fd"
        # glider lanes in recipes are relative to 2*(self.cur//8)
        self.delayed2, self.delayed1 = [{},{}], [{},{}] # portions of candidate salvas not yet decided to connect to the recipe, delayed2 does not contain last 2 gliders, delayed1 does not contain last glider (the glider currently considered)
        self.delayed1[0][0],self.delayed1[1][0]=("0:",0, 0),("0:",0, 0) # (compressed sequence so far, its length, number of comments after the last command)
        self.output = ["",""] # to be made by self.flush from subresults
        # curAfterLastEmission -> (letterstring,cost)

        self.delayed = [{},{}] # curerntly working on similarly as self.delayed1, self.delayed2 to be "rotated" after all options are processed
        self.comments = [] # for commented code
        self.l2name['@'] = '@'  # for commented code
        # curAfterLastEmission -> ((predecessorkey,predecessorlevel,letterstring after predecessor),cost)

    #(letterstring, cost, sgliders)
    def get_move(self, sync, dist):
        #print (f"get_move({sync},{dist})")
        if dist < self.mMinMinus:
            e = (dist - self.mMinMinus) // (-self.mMinusPeriod)
            moveBase = self.m[f"[{sync}]_{dist+e*self.mMinusPeriod}"]
            rpos = moveBase[0].find(self.mMinus+self.mPlus*6)
            move = moveBase[0][:rpos] + (self.mMinus+self.mPlus*6)*(-e) + moveBase[0][rpos:]
            cost = moveBase[1]-e*96
            sg = moveBase[2]-e*2
            ret=(move, cost, sg)
        elif dist > self.mMaxPlus:
            e = (self.mMaxPlus - dist) // self.mPlusPeriod
            moveBase = self.m[f"[{sync}]_{dist+e*self.mPlusPeriod}"]
            rpos = moveBase[0].find(self.mPlus*8)
            move = moveBase[0][:rpos] + (self.mPlus*8)*(-e) + moveBase[0][rpos:]
            cost = moveBase[1]-e*8
            sg = moveBase[2]-e*0
            ret=(move, cost, sg)
        else:
            ret = self.m[f"[{sync}]_{dist}"]
        return ret

    #[(letterstring, cost, sgliders)]
    def get_xoptions(self, sync, phasedir, lanedist):
        #print (f"get_move({sync},{dist})")
        options=[]
        if lanedist < self.xMinMinus[phasedir]:
            e = (lanedist - self.xMinMinus[phasedir]) // (-self.xMinusPeriod)
            key = f"[{sync}]_{phasedir}{lanedist+e*self.xMinusPeriod}"
            for o in self.x[key]:
                rpos = o[0].find(self.mMinus+self.mPlus*6)
                move = o[0][:rpos] + (self.mMinus+self.mPlus*6)*(-e) + o[0][rpos:]
                cost = o[1]-e*96
                sg = o[2]-e*2
                options.append((move,cost,sg))
        elif lanedist > self.xMaxPlus[phasedir]:
            e = (self.xMaxPlus[phasedir] - lanedist) // self.xPlusPeriod
            key = f"[{sync}]_{phasedir}{lanedist+e*self.xPlusPeriod}"
            for o in self.x[key]:
                rpos = o[0].find(self.mPlus*8)
                move = o[0][:rpos] + (self.mPlus*8)*(-e) + o[0][rpos:]
                cost = o[1]-e*8
                sg = o[2]-e*0
                options.append((move, cost, sg))
        else:
            options = self.x[f"[{sync}]_{phasedir}{lanedist}"]
        return options

    #[(letterstring, cost, sgliders, lane0)] to be shifted to p_lane latter
    def get_xxpreoptions(self, p_laneMod2, lanedif, pphasedir, phasedir):
        #there is curreently at most one match, so we do not bother with multiplicity
        #maybe TODO make it general rather the LL/RR case, but we do not have lr/rl moves in the simkinECCA.txt yet (not worth the minimal possible use) side switching now prevents emission pairs
        if pphasedir[-1]+phasedir[-1]=='LL':
            name = f"ll{p_laneMod2}_{lanedif}"
            if name in self.recipes:
                #simple match
                #print (f"ll match {name}")
                recipe = self.recipes[name]
                info = recipe[1].split(";l")
                if pphasedir[0]!="b" and pphasedir[0]!="eo"[int(info[1].split(",")[0])%2]:
                    #print (f"pphase wrong {pphasedir} {'eo'[int(info[1].split(',')[0])%2]}")
                    return []
                if phasedir[0]!="b" and phasedir[0]!="eo"[int(info[2].split(",")[0])%2]:
                    #print (f"phase wrong {phasedir} {'eo'[int(info[2].split(',')[0])%2]}")
                    return []
                return [(self.name2l[name],recipe[2]+120*recipe[3],recipe[3],int(info[1].split(",")[1]))]
            name = f"ll{p_laneMod2}" #there is only one such recipe, otherwise we should make changes there
            if name in self.recipes:
                #print (f"ll match {name}")
                recipe = self.recipes[name]
                info = recipe[1].split(";l")
                if pphasedir[0]!="b" and pphasedir[0]!="eo"[int(info[1].split(",")[0])%2]:
                    #print (f"pphase wrong {pphasedir} {'eo'[int(info[1].split(',')[0])%2]}")
                    return []
                baselanedif = int(info[1].split(",")[2]) # more general alternative would to have baselanedif in _o,_e parts
                if lanedif<baselanedif:
                    #print (f"lanedif too small")
                    return []
                name2 = f"ll{p_laneMod2}_{'eo'[lanedif%2]}"
                recipe2 = self.recipes[name2]
                info2 = recipe2[1].split(";l")
                if phasedir[0]!="b" and phasedir[0]!="eo"[int(info2[1].split(",")[0])%2]:
                    #print (f"phase wrong {phasedir} {'eo'[int(info2[1].split(',')[0])%2]}")
                    return []
                #print (f"lanedif {lanedif} baselanedif {baselanedif} dif//2 {(lanedif-baselanedif)//2}")
                minfo = self.get_move(0,8*((lanedif-baselanedif)//2)) #positive moves do not depend on sync (the sync is 0)
                return [(self.name2l[name]+minfo[0]+self.name2l[name2],
                    recipe[2]+120*recipe[3]+minfo[1]+recipe2[2]+120*recipe2[3],
                    recipe[3]+minfo[2]+recipe2[3],
                    int(info[1].split(",")[1]))]
        elif pphasedir[-1]+phasedir[-1]=='RR':
            name = f"rr{p_laneMod2}_{lanedif}"
            if name in self.recipes:
                #simple match
                #print (f"ll match {name}")
                recipe = self.recipes[name]
                info = recipe[1].split(";r")
                if pphasedir[0]!="b" and pphasedir[0]!="eo"[int(info[1].split(",")[0])%2]:
                    #print (f"pphase wrong {pphasedir} {'eo'[int(info[1].split(',')[0])%2]}")
                    return []
                if phasedir[0]!="b" and phasedir[0]!="eo"[int(info[2].split(",")[0])%2]:
                    #print (f"phase wrong {phasedir} {'eo'[int(info[2].split(',')[0])%2]}")
                    return []
                return [(self.name2l[name],recipe[2]+120*recipe[3],recipe[3],int(info[1].split(",")[1]))]
        return []

    #[(letterstring, cost, sgliders)]
    def get_xxoption(self, sync, lane0evendist, xxpreoption):
        #print (f"get_lloption({sync},{lane0evendist},({self.pack_letters(llpreoption[0])},{llpreoption[1]},{llpreoption[2]},{llpreoption[3]}))")
        os = int(self.recipes[self.l2name[xxpreoption[0][0]]][0][1])
        shift = lane0evendist - xxpreoption[3]
        minfo = self.get_move(sync,os-sync+4*shift)
        return (minfo[0]+xxpreoption[0],minfo[1]+xxpreoption[1],minfo[2]+xxpreoption[2])

    def pack_options(self,options):
        res=" "
        for option in options:
            res+=f"({self.pack_letters(option[0])},{option[1]},{option[2]}),"
        return res[:-1]

    def letters2names(self, letter_string):
        names = ""
        for l in letter_string:
            names += self.l2name[l]+" "
        return names[:-1]

    def names2exttimedeltas(self, names_string):
        comment_index = 0
        names = names_string.split(" ")
        recipe = []
        for name in names:
            if name == '@':
                recipe.append("--"+self.comments[comment_index]+"\n")
                comment_index += 1
            else:
                recipe.append(self.recipes[name][0])
        return " ".join(recipe)

    def jointimedeltas(self, ext_td, current_total=0):
        etd_lanes = ext_td.split("\n")
        current_parenthesis, current_plus = 0, 0
        synced, started = False, False
        tds = []
        for etd_lane in etd_lanes:
            etds = etd_lane.split("--")[0].split(" ")
            for etd in etds:
                if len(etd)>0:
                    if etd[0]=="(":
                        if not synced:
                            print("consecutive parenthesis!")
                        else:
                            current_parenthesis = int(etd[1:-1])
                            synced = False
                    elif etd[0]=="[":
                        if synced:
                            print("consecutive square brackets!")
                        if not started:
                            if current_parenthesis>0:
                                tds.append(f"({current_parenthesis + current_plus})")
                            elif current_plus>0:
                                tds.append(f"+{current_plus}")
                            tds.append(etd)
                            started = True
                        else:
                            td = current_parenthesis + current_plus
                            psplit = (etd[1:-1]+"%8").split('%') # %8 default
                            rem = (int(psplit[0]) - td - current_total) % int(psplit[1])
                            tds.append(f"{td+rem}")
                            current_total += td+rem
                            current_parenthesis, current_plus = 0, 0
                        synced = True
                    elif etd[0]=="+":
                        if synced:
                            print("+ at synced state!")
                        current_plus += int(etd[1:])
                    else:
                        if not synced:
                            print("exact delay when not synced!")
                        delay = int(etd)
                        tds.append(etd)
                        current_total += delay
            tds.append("--"+"--".join(etd_lane.split("--")[1:])+"\n")
        if current_parenthesis > 0:
            tds.append(f"({current_parenthesis + current_plus})")
            current_total += current_parenthesis + current_plus
            current_parenthesis, current_plus = 0, 0
        return " ".join(tds),current_total

    def pack_delayed1(self, delayed):
        res=""
        for key,value in delayed.items():
            res += f" {key}:({self.pack_letters(value[0])},{value[1]},{value[2]})"
        return res

    def pack_subresults(self):
        res=""
        for i in range(len(self.subresults)):
            s_sr=self.subresults[i].split(":")
            if len(s_sr)>1:
                res+=f"\n{i}={s_sr[0]}:{self.pack_letters(s_sr[1])}"
        return res[1:]

    def process_goptions(self,goptions):

        phaseswitching = {"b0L":"bL", "b1L":"bL", "o0L":"oL", "o1L":"eL", "e0L":"eL", "e1L":"oL", "r0L":"r_", "r1L":"r_", "l0L":"l_", "l1L":"l_", "t0L":"l_", "t1L":"l_",
                          "b0R":"bR", "b1R":"bR", "o0R":"oR", "o1R":"eR", "e0R":"eR", "e1R":"oR", "r0R":"r_", "r1R":"r_", "l0R":"l_", "l1R":"l_", "t0R":"r_", "t1R":"r_"
                          }
        for extra in self.extras:
            phaseswitching[f"{extra}0L"]=f"{extra}_"[0:2]
            phaseswitching[f"{extra}1L"]=f"{extra}_"[0:2]
            phaseswitching[f"{extra}0R"]=f"{extra}_"[0:2]
            phaseswitching[f"{extra}1R"]=f"{extra}_"[0:2]
        # b,e,o gliders l,r blocks

        self.delayed=[{},{}]
        def updateIfBetter(key, phaseswitch, move, cost):
            #always made move includes comments so pending comments are cleaned
            #print(f"uib {key},{self.pack_letters(move[2])},{cost}")
            if (not key in self.delayed[phaseswitch]):
                self.delayed[phaseswitch][key] = (move, cost)
                return True
            if self.delayed[phaseswitch][key][1] > cost:
                self.delayed[phaseswitch][key] = (move, cost)
                return True
            else:
                return False
        #print(f"process_options {goptions} len(delayed2) {len(self.delayed2[0])},{len(self.delayed2[1])} len(delayed1) {len(self.delayed1[0])},{len(self.delayed1[1])}")
        #print(f"subresults {self.pack_subresults()}")
        #print (f"delayed 2[0]{self.pack_delayed1(self.delayed2[0])}")
        #print (f"delayed 2[1]{self.pack_delayed1(self.delayed2[1])}")
        #print (f"delayed 1[0]{self.pack_delayed1(self.delayed1[0])}")
        #print (f"delayed 1[1]{self.pack_delayed1(self.delayed1[1])}")
        if goptions == ['l'] or goptions == ['r']:
            self.direction = 'L' if goptions[0]=='l' else 'R' # I have expected I should do other stuff as well and check "doing nothing" if already 'L' ... it 'L' side mode prevents llmove
            goptions=[]
            for phaseswitch in range(2):
                for key, value in self.delayed1[phaseswitch].items():
                    updateIfBetter(key, phaseswitch, (key, 1, '@'*value[2]), value[1]) # delayed correspond to doing nothing ... required to roll delayed2 out as we do not process glider pairs emited to different directions (not worth implementing)
        elif len(goptions) == 1 and (goptions[0][0] == 'w' or goptions[0][0] == 'v'):
            repeat = 1 if len(goptions[0])==1 else int(goptions[0][1:])
            figure_eight = (goptions[0][0] == 'v')
            goptions=[]
            # requires A = +1, B = [0] (90)
            for phaseswitch in range(2):
                for key, value in self.delayed1[phaseswitch].items():
                    figure_eight_min=73
                    checkpoint_min = 25
                    wd = self.name2l['remove_checkpoint']
                    if (repeat >= figure_eight_min) and figure_eight:
                        wy = self.name2l['eater_with_figure_eight']
                        wmove = 'A' * (21-(key%8)) + wy + ('A'*120)*(repeat-figure_eight_min)+'A'*113 + wd + wd + 'A' * (17+key%8)
                    elif repeat >= checkpoint_min:
                        wz = self.name2l['checkpoint_activated']
                        wmove = 'A' * (21-(key%8)) + wz + ('A'*120)*(repeat-checkpoint_min)+'A'*54 + wd + 'A' * (17+key%8)
                    elif repeat > 2:
                        w3 = self.name2l['wait3']
                        w3r = repeat // 3
                        wmove = 'A' * (19-(key%8)) + w3 + ('A'*30+w3)*(w3r-1)
                        if repeat - 3*w3r > 1:
                            w2 = self.name2l['wait2']
                            wmove += 'A'*28 + w2 + 'A' * (13+key%8)
                        elif repeat > 3*w3r:
                            wmove += 'A'*27 + 'B' + 'A' * (14+key%8)
                        else:
                            wmove += 'A' * (11+key%8)
                    elif repeat > 1:
                        w2 = self.name2l['wait2']
                        wmove = 'A' * (17-(key%8)) + w2 + 'A' * (13+key%8)
                    else:
                        wmove = 'A' * (16-(key%8)) + 'B' + 'A' * (14+key%8)
                    #print(f"wmove {self.pack_letters(wmove)}")
                    ncost = value[1] + 120*repeat
                    ncur = key
                    nmove = (key, 1, '@'*value[2]+wmove) # real update would be during step forward
                    updateIfBetter(ncur, phaseswitch, nmove, ncost)
        elif len(goptions) == 1 and goptions[0][0] == 'i':
            repeat = 1 if len(goptions[0])==1 else int(goptions[0][1:])
            goptions=[]
            for phaseswitch in range(2):
                for key, value in self.delayed1[phaseswitch].items():
                    wmove = 'A' * (120*repeat) # requires A = +1
                    ncost = value[1] + 120*repeat
                    ncur = key+120*repeat
                    nmove = (key, 1, '@'*value[2]+wmove) # real update would be during step forward
                    updateIfBetter(ncur, phaseswitch, nmove, ncost)
        else:
            for phaseswitch in range(2):
                if self.prev_goptions != []:
                    for pgoption in self.prev_goptions:
                        if len(pgoption):
                            if pgoption[1]>'9':
                                pphasedir, p_lane = phaseswitching[f"{pgoption[0:2]}{phaseswitch}{self.direction}"], int(pgoption[2:])
                            else:
                                pphasedir, p_lane = phaseswitching[f"{pgoption[0]}{phaseswitch}{self.direction}"], int(pgoption[1:])
                            for goption in goptions:
                                if len(goption):
                                    if len(goption)<2:
                                        print(f"short goption:{goption}")
                                    if goption[1]>'9':
                                        phasedir, lane = phaseswitching[f"{goption[0:2]}{phaseswitch}{self.direction}"], int(goption[2:])
                                    else:
                                        phasedir, lane = phaseswitching[f"{goption[0]}{phaseswitch}{self.direction}"], int(goption[1:])
                                    lanedif = lane-p_lane
                                    xxpreoptions = self.get_xxpreoptions(p_lane%2,lanedif,pphasedir,phasedir)
                                    #print (f"xxpreoptions: {xxpreoptions}")
                                    for xxpreoption in xxpreoptions:
                                        #print(f"trying ({self.pack_letters(xxpreoption[0])},{xxpreoption[1]},{xxpreoption[2]},{xxpreoption[3]})")
                                        for key, value in self.delayed2[phaseswitch].items():
                                            xxoption = self.get_xxoption(key%8,p_lane-2*(key//8),xxpreoption)
                                            ncost = value[1] + xxoption[1]
                                            ncur = key + xxoption[1] - 120*xxoption[2]
                                            nmove = (key, 2, '@'*value[2] + xxoption[0]) # real update would be during step forward
                                            updateIfBetter(ncur, phaseswitch, nmove, ncost)
                for goption in goptions:
                    if len(goption):
                        if goption[1]>'9':
                            phasedir, lane = phaseswitching[f"{goption[0:2]}{phaseswitch}{self.direction}"], int(goption[2:])
                        else:
                            phasedir, lane = phaseswitching[f"{goption[0]}{phaseswitch}{self.direction}"], int(goption[1:])
                        for key, value in self.delayed1[phaseswitch].items():
                            xoptions = self.get_xoptions(key%8, phasedir, lane-2*(key//8))
                            #print(f"xoptions [{key%8}]_{phasedir}{lane-2*(key//8)}: {self.pack_options(xoptions)}")
                            for xoption in xoptions:
                                ncost = value[1] + xoption[1]
                                ncur = key + xoption[1] - 120*xoption[2]
                                nmove = (key, 1, '@'*value[2] + xoption[0]) # real update would be during step forward
                                updateIfBetter(ncur, phaseswitch, nmove, ncost)
        self.prev_goptions = goptions

    #extends the options DAG and if it is "tally" it outputs already known
    def preprocess_glider(self, glider):
        def updateIfBetter(cur,phaseswitch,movecostcomments):
            if not cur in self.delayed1[phaseswitch]:
                self.delayed1[phaseswitch][cur]=movecostcomments
            elif movecostcomments[1] < self.delayed1[phaseswitch][cur][1]:
                self.delayed1[phaseswitch][cur]=movecostcomments

        if glider == '%':
            keys0 = self.delayed1[0].keys()
            for key1 in self.delayed1[1].keys():
                updateIfBetter(key1,0,(self.delayed1[1][key1][0]+'@'*self.delayed1[1][key1][2],self.delayed1[1][key1][1],0))
            for key0 in keys0:
                updateIfBetter(key0,1,(self.delayed1[0][key0][0]+'@'*self.delayed1[0][key0][2],self.delayed1[0][key0][1],0))
            #print("done? %")
        else:
            goptions = glider.split("|")
            self.process_goptions(goptions)
            for phaseswitch in range(2):
                if len(self.delayed[phaseswitch])==1 and len(self.delayed1[phaseswitch])==1:
                    #we probably can flush known "history"
                    for key, value in self.delayed[phaseswitch].items():
                        if value[0][1] == 1: #mark of normal emission
                            #print (f"partial output[{phaseswitch}] {self.pack_delayed1(self.delayed1[phaseswitch])} {key} {value}")
                            self.cur[phaseswitch] = value[0][0]
                            joiner = len(self.subresults)
                            self.subresults.append(self.delayed1[phaseswitch][self.cur[phaseswitch]][0])
                            #print(f"self.subresults[{joiner}]='{self.pack_letters(self.subresults[joiner])}'")
                            self.delayed1[phaseswitch][value[0][0]]=(f"{joiner}:",self.delayed1[phaseswitch][value[0][0]][1],self.delayed1[phaseswitch][value[0][0]][2])
                for key, value in self.delayed[phaseswitch].items(): #let us include the history (if not cut) and allocate comments counter
                    if value[0][1] == 1:
                        self.delayed[phaseswitch][key]=(self.delayed1[phaseswitch][value[0][0]][0]+value[0][2], value[1], 0)
                    else:
                        #print (f"self_delayed update2 (({value[0][0]},{value[0][1]},{self.pack_letters(value[0][2])}),{value[1]}) {self.pack_delayed1(self.delayed2[phaseswitch])}")
                        self.delayed[phaseswitch][key]=(self.delayed2[phaseswitch][value[0][0]][0]+value[0][2], value[1], 0)

            self.delayed2,self.delayed1 = self.delayed1,self.delayed

    #selects the emission with minimal cost, not considering the final .cur
    def flush(self):
        for phaseswitch in range(2):
            bestkey = min(self.delayed1[phaseswitch], key=lambda x:self.delayed1[phaseswitch][x][1])
            print (f"finally {phaseswitch}: cost {self.delayed1[phaseswitch][bestkey][1]}")
            self.cur[phaseswitch] = bestkey
            output = (self.delayed1[phaseswitch][bestkey][0]+'@'*self.delayed1[phaseswitch][bestkey][2]).split(":")
            while int(output[0])>0:
                output = (self.subresults[int(output[0])]+output[1]).split(":")
            self.output[phaseswitch]=output[1]
        return

    def build_with_block (self):
        self.cur = [0,0]
        self.subresults = [""]
        self.delayed2, self.delayed1 = [{},{}], [{},{}] # portions of candidate salvas not yet decided to connect to the recipe, delayed2 does not contain last 2 gliders, delayed1 does not contain last glider (the glider currently considered)
        self.delayed1[0][0],self.delayed1[1][0]=("0:=<",0,0),("0:=<",0,0)
        self.prev_goptions = []
        self.output = ["",""]

    def build_clean (self):
        self.cur = [0,0]
        self.subresults = [""]
        self.delayed2, self.delayed1 = [{},{}], [{},{}] # portions of candidate salvas not yet decided to connect to the recipe, delayed2 does not contain last 2 gliders, delayed1 does not contain last glider (the glider currently considered)
        self.delayed1[0][0],self.delayed1[1][0]=("0:=\\",0,0),("0:=\\",0,0)
        self.prev_goptions = []
        self.output = ["",""]

    def convert_to_speboe(self):
        treshold = -1
        maintd,td="",""
        for phaseswitch in range(2):
            maintd = td
            if self.cur[phaseswitch] > treshold:
                names = self.letters2names(self.output[phaseswitch])
                #TODO we should make 2 letters for it to be able to incorporate the escaping gliders in the code
                escapes = 3 + self.cur[phaseswitch] // 120
                exttd = self.names2exttimedeltas(names) +f" [95%120] 180 204 96 (90){' [2] (90)'*(escapes//2)}{' [4] (90)'*(escapes%2)} [0%2] 91 90 104 121 121 96 99 112 94 102 94 115 231 111 118 91 92 108 129 (90)"
                td = self.jointimedeltas(exttd)
                print (f"{phaseswitch}: {td}")
        return maintd

    def compile(self, gliders): # should obtain lanes instead of gliders process individual lanes upto optional -- and add '@' marks whenever -- appeared and store the comment  (be aware on glider pair solutions)
        autocomments = 0
        for gliderlanes in gliders.split("\n"):
            lane_parts = gliderlanes.split("--")
            if (len(lane_parts)==2) and (lane_parts[1] == "#"):
                autocomments = 100
            for x in lane_parts[0].split():
                self.preprocess_glider(x)
                if autocomments > 0:
                    self.comments.append(x)
                    for phaseswitch in range(2):
                        for key in self.delayed1[phaseswitch].keys():
                            self.delayed1[phaseswitch][key]=(self.delayed1[phaseswitch][key][0],self.delayed1[phaseswitch][key][1],self.delayed1[phaseswitch][key][2]+1) # adding end of lane mark
                            #print(f'self.delayed1[{phaseswitch}][{key}]=({self.pack_letters(self.delayed1[phaseswitch][key][0])},{self.delayed1[phaseswitch][key][1]},{self.delayed1[phaseswitch][key][2]})')
                        for key in self.delayed2[phaseswitch].keys():
                            self.delayed2[phaseswitch][key]=(self.delayed2[phaseswitch][key][0],self.delayed2[phaseswitch][key][1],self.delayed2[phaseswitch][key][2]+1) # adding end of lane mark
                            #print(f'self.delayed2[{phaseswitch}][{key}]=({self.pack_letters(self.delayed2[phaseswitch][key][0])},{self.delayed2[phaseswitch][key][1]},{self.delayed2[phaseswitch][key][2]})')
                    autocomments -= 1
            comment = "--".join(lane_parts[1:])
            if len(comment)>0:
                self.comments.append(comment)
                #print(f'self.comments[{len(self.comments)-1}]={self.comments[-1]}')
                for phaseswitch in range(2):
                    for key in self.delayed1[phaseswitch].keys():
                        self.delayed1[phaseswitch][key]=(self.delayed1[phaseswitch][key][0],self.delayed1[phaseswitch][key][1],self.delayed1[phaseswitch][key][2]+1) # adding end of lane mark
                        #print(f'self.delayed1[{phaseswitch}][{key}]=({self.pack_letters(self.delayed1[phaseswitch][key][0])},{self.delayed1[phaseswitch][key][1]},{self.delayed1[phaseswitch][key][2]})')
                    for key in self.delayed2[phaseswitch].keys():
                        self.delayed2[phaseswitch][key]=(self.delayed2[phaseswitch][key][0],self.delayed2[phaseswitch][key][1],self.delayed2[phaseswitch][key][2]+1) # adding end of lane mark
                        #print(f'self.delayed2[{phaseswitch}][{key}]=({self.pack_letters(self.delayed2[phaseswitch][key][0])},{self.delayed2[phaseswitch][key][1]},{self.delayed2[phaseswitch][key][2]})')
        self.flush()
        maintd,td="",""
        for phaseswitch in range(2):
            maintd = td
            print (f"{phaseswitch}: {self.pack_letters(self.output[phaseswitch])}")
            names = self.letters2names(self.output[phaseswitch])
            #print (names)
            exttd = self.names2exttimedeltas(names)
            #print (exttd)
            td = self.jointimedeltas(exttd)
            print (td)
        return maintd