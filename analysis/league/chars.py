from paths import EXPORT, SITE
import pandas as pd, sys
CHAR={0:"Mario",1:"Luigi",2:"DK",3:"Diddy",4:"Peach",5:"Daisy",6:"Yoshi",7:"Baby Mario",8:"Baby Luigi",9:"Bowser",10:"Wario",11:"Waluigi",12:"Koopa",13:"Toad",14:"Boo",15:"Toadette",16:"Shy Guy",17:"Birdo",18:"Monty",19:"Bowser Jr",20:"Paratroopa",21:"Pianta",22:"Pianta",23:"Pianta",24:"Noki",25:"Noki",26:"Noki",27:"Bro",28:"Toadsworth",29:"Toad",30:"Toad",31:"Toad",32:"Toad",33:"Magikoopa",34:"Magikoopa",35:"Magikoopa",36:"Magikoopa",37:"King Boo",38:"Petey",39:"Dixie",40:"Goomba",41:"Paragoomba",42:"Koopa",43:"Paratroopa",44:"Shy Guy",45:"Shy Guy",46:"Shy Guy",47:"Shy Guy",48:"Dry Bones",49:"Dry Bones",50:"Dry Bones",51:"Dry Bones",52:"Bro",53:"Bro"}
def table(cg):
    cg=cg.assign(char=cg.char_id.map(CHAR))
    g=cg.groupby("char")[["at_bats","hits","singles","doubles","triples","homeruns","walks_bb","walks_hit","sac_flys","strikeouts"]].sum()
    g["games"]=cg.groupby("char").size()
    g["AVG"]=g.hits/g.at_bats; g["SLG"]=(g.singles+2*g.doubles+3*g.triples+4*g.homeruns)/g.at_bats
    g["OBP"]=(g.hits+g.walks_bb+g.walks_hit)/(g.at_bats+g.walks_bb+g.walks_hit+g.sac_flys)
    g["HR_rate"]=g.homeruns/g.at_bats
    return g
if __name__=="__main__":
    X=EXPORT
    pg=pd.read_csv("player_games.csv"); cg=pd.read_csv(X+"character_game_summary.csv"); cg=cg[cg.game_id.isin(pg.game_id)]
    t=table(cg); print(t[["games","at_bats","AVG","OBP","SLG","homeruns"]].round(3).sort_values("SLG",ascending=False).to_string())
    print((cg.hits.sum()/cg.at_bats.sum()).round(3))
