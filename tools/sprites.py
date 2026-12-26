"""Hand-drawn sprites. Front-facing ones store the left half only."""
from pixel import mirror

CROWN = mirror([
    ".....y.....y",
    ".....yy...yy",
    ".....yyy.yyy",
    ".....yyyyyyr",
    ".....YYYYYYY",
])
HAT = mirror([
    "...........V",
    "..........Vv",
    "..........Vv",
    ".........Vvv",
    "........Vvvy",
    "........Vvvv",
    ".......Vvvvv",
    "......Vyyyyy",
    "..VVVVVvvvvv",
    "...VVVVVVVVV",
])
CAT_HEAD = [
    "..kk........",
    "..kok.......",
    "..kopk......",
    "..koppkkkkkk",
    "..koppoooooO",
    "..koooooooOo",
    ".koooooooooo",
    ".kooOooooooo",
    ".koooooooooo",
    ".koookkkoooo",
    ".koookwkoooo",
    ".koookekooow",
    ".kppooooowwp",
    ".kooooookwwk",
    ".kOooooowkkw",
    "..kOooooowww",
    "...kkkkkkkkk",
]
CAT_BODY = [
    "...kOoooowww",
    "..kOooooowww",
    "..koooooowww",
    "..kooooooOww",
    "..kooOoooOww",
    "..kooOoookww",
    "..kwwwkwwwkO",
    "...kkkkkkkkk",
]
CAT = mirror(CAT_HEAD + CAT_BODY)
DOG = mirror([
    "....kkkkkkkk",
    "..kkbbbbbwww",
    ".kBBkbbbbbww",
    ".kBBkbbbbbww",
    ".kBBBbbbbbww",
    ".kBBBbbbbbww",
    ".kBBkbwkbbww",
    ".kBBkbkkbbww",
    ".kBBkbkkbwww",
    ".kBBkbbbbwww",
    ".kBBkbbbwwkk",
    ".kBBkbbwwwkk",
    "..kkkbbwwwwk",
    "....kbbwwkkw",
    ".....kkwwwpp",
    ".......kkkkp",
    "....ksssSuuu",
    "..kksssSuuuu",
    ".kssSkssSuuy",
    ".ksSkksssuyy",
    ".ksSksssSuuy",
    ".kbbksssSuuu",
    "..kkkssskuuu",
    "...kSSSkkkkk",
    "...kkkkk....",
])
CAT_WALK = [[
    "................k..k..",
    "...............kokkok.",
    "k..............kooook.",
    "kk.............kobobkk",
    ".kk............koopok.",
    ".kok..kkkkkkkkkkoook..",
    "..kokkoOooOooOooookk..",
    "...kooooooooooooook...",
    "....kooooooooooook....",
    "....koowwwwwwwoook....",
] + legs for legs in (
    ["....kokkokk.kokkok....", "....kok.kok.kok.kok...", "....kkk.kkk.kkk.kkk..."],
    ["....kookok..kookok....", ".....kokok...kokok....", ".....kkkkk...kkkkk...."],
)]
for _f in CAT_WALK:  # single-pixel dark eyes
    _f[3] = _f[3].replace("b", "k")
DOG_WALK = [[
    "................kk..kk..",
    "................kokkok..",
    "................koooook.",
    ".kk.............kokowwkk",
    "kwk.kkkkkkkkkkkkooowwwwk",
    "kookoooooooooooooowwkkk.",
    ".kkooooooooooooowwwwk...",
    "..koooooooooooowwwwk....",
    "..koooooooooooowwwwk....",
    "..kwwooooowwwwwwwwwk....",
] + legs for legs in (
    ["..kwwkkwwkkkwwkkwwk.....", "..kwk..kwk..kwk..kwk....", "..kkk..kkk..kkk..kkk...."],
    ["..kkwkwwkk..kkwkwwk.....", "...kwkwk.....kwkwk......", "...kkkkk.....kkkkk......"],
)]
SWORD = [
    "...........kk", "..........ksk", ".........kssk", "........kssk.", ".......kssk..",
    "......kssk...", ".kk..kssk....", ".kyykssk.....", "..kyysk......", "..kkyyk......",
    ".knkkyyk.....", "knk..kkk.....", "kk...........",
]
SHIELD = mirror([
    "kkkkkk", "kssyyy", "ksuuuy", "ksuuyy", "ksuyyy", "ksuuyy", "ksuuuy", "ksuuuu",
    ".ksuuu", "..ksuu", "...ksu", "....kk",
])
POTION = mirror([
    "...kkk", "...knn", "...kkk", "...ksc", "...ksc", "..ksvv", ".ksvvv", "ksvvvv",
    "kvvvpv", "kvvvvv", ".kvvvv", "..kkkk",
])
PAW = [".kk.kk.", ".kk.kk.", "k.....k", "k.kkk.k", ".kkkkk.", ".kkkkk.", "..k.k.."]
HEART = [".kk.kk.", "krrkrrk", "krwrrrk", "krrrrrk", ".krrrk.", "..krk..", "...k..."]
FLAME = [[
    "...y...", "..yy...", "..yfy..", ".yffyy.", ".yfffy.", "yffrffy", "yfrrrfy", ".frrrf.",
], [
    "....y..", "...yy..", "..yfy..", ".yyffy.", ".yfffy.", "yffrffy", "yfrrrfy", ".frrrf.",
]]
# Quest icons (16x16)
PALM = [
    "kkkkkkkkkkkkkkkk", "kVVVVVVVVVVVVVVk", "kVVVVeeVVeeVVVVk", "kVVVeeeeeeeeVVVk",
    "kvveevveeevveevk", "kvevvveeeveevevk", "kpvvppnnppppevpk", "kppppynnyyyppppk",
    "kpppyynnyyyypppk", "kfffyynnyyyyfffk", "kfffyynnyyyyfffk", "kUUUUnnUUUUUUUUk",
    "kUcccnnccccUUUUk", "kUUUnnnnUUccUUUk", "kttttttttttttttk", "kkkkkkkkkkkkkkkk",
]
SERVER = [
    "kkkkkkkkkkkkkkkk", "keeeeeeeeeeeeeek", "keeeeeeeeeeeeeek", "kbebbebbbebebbek",
    "kbbbbbbbbbbbbbbk", "kkkkkkkkkkkkkkkk", "ksSSSSSSSSSeSySk", "kSkkkkkkkSSSSSSk",
    "kkkkkkkkkkkkkkkk", "ksSSSSSSSSSeSySk", "kSkkkkkkkSSSSSSk", "kkkkkkkkkkkkkkkk",
    "ksSSSSSSSSSeSrSk", "kSkkkkkkkSSSSSSk", "kSSSSSSSSSSSSSSk", "kkkkkkkkkkkkkkkk",
]
TREE = [
    "kkkkkkkkkkkkkkkk", "kttttttttttttttk", "ktrrtttttttttktk", "ktrrkttttttkkttk",
    "kttttkttttkttttk", "kttttukkkktttttk", "ktttktttttkttttk", "kttkttmmmttkkttk",
    "ktkkttmmmttttktk", "kttttkmmmtttttuk", "ktttktmmmtttttkk", "kttkttttktttttkk",
    "ktuktttttkkttktk", "ktttttttttteektk", "kttttttttttteetk", "kkkkkkkkkkkkkkkk",
]
STAR = ["...k...", "..kyk..", "kkkykkk", "kyyyyyk", ".kyyyk.", "kyykyyk", "kkk.kkk"]
CUP = mirror([
    "..kkkkkk", ".kkywyyy", "kykywyyy", "kykywyyy", "kykywyyy", ".kkywyyy", "..kyyyyy", "...kyyyy",
    "....kYYY", ".....kkY", "......kY", "......kY", "....kkYY", "...knnnn", "...kkkkk",
])
MOUSE = [[
    "......gg.", ".gggggkgg", "ggggggggp", "g.g..g...",
], [
    "......gg.", ".gggggkgg", "ggggggggp", "..g.g....",
]]
BUTTERFLY = [["cc.cc", "ccvcc", ".cvc.", "cc.cc"], ["..c..", ".cvc.", "..v..", ".c.c."]]
