import json
src = json.load(open('/mnt/project-files/clips/battery-1pct/ai/batch.json'))
p0 = src['requests'][0]['params']
tpl = p0['prompt']; style = tpl[tpl.index('STYLE (must'):]
ME = "ME = the MASCOT, first sprite on the cast sheet: black short quiff hair, light skin, navy suit jacket, ivory shirt, orange tie, navy trousers, never wears glasses."
HER = "HER = the WOMAN, second sprite on the cast sheet: long loose straight dark-brown hair down past the shoulders, light skin, golden-yellow top, brown skirt, no glasses."
PAL = "PAL = the COWORKER from the cast sheet: spiky dark hair, darker skin, orange shirt."
def cast(who):
    s = "CAST (copy EXACTLY from the cast reference sheet, same chibi template): "
    for k,v in (('ME',ME),('HER',HER),('PAL',PAL)):
        if k in who: s += v + " "
    s += ("ME is the ONLY person in the image; no other people, no animals. " if who == ['ME'] else
          f"Exactly these {len(who)} people, nobody else. " if who else "NO people at all in the image. ")
    return s
ONE = "Phones are modern black smartphones; anything on screens is plain shapes and simple pictures with NO text, NO letters, NO numbers. ONE SINGLE full-frame image, NOT a comic, NO panels. "
MOOD = "Mood: gentle, romantic, quietly emotional, soft warm lighting, cinematic. "
ROOM = "SMALL ROOM SET (same in every room shot): a small rented bedroom, plain muted-blue walls #294575 (NOT purple), brown wooden floor, a single bed with ivory blanket and orange pillow, a small wooden desk with a laptop by a window. "
NIGHT = "Night: room dark navy, warm small desk lamp or the cool glow of a screen is the light. "
PH = "Close-up of a black smartphone held upright in ME's mitten hand (only the hand and navy suit sleeve visible), filling most of the frame, dark navy background, the screen shows: "
SC = [
("hook",["ME"],"if you are under thirty and want to be rich",ROOM+NIGHT+"ME sits on the edge of his bed holding his glowing phone, looking up out of the window at a HUGE glowing golden full moon filling the window, wistful dreamy face, a few stars. ONE ACTION: dreaming toward the moon."),
("ai",["ME"],"you grew up with the internet, and now AI is in your hands",ROOM+NIGHT+"ME sits at the desk facing the open laptop; the laptop screen glows and shows a friendly simple round robot-head icon (the AI) smiling back at him. ME looks at it amazed. ONE ACTION: meeting the AI helper."),
("ways",["ME"],"you know there are countless ways to make money",ROOM+NIGHT+"ME sits at the desk, and from the laptop screen many small glowing icons float up into the air around him like fireflies: a shopping bag, a video play button, a gold coin, a camera, a parcel box. ME looks around at them with wonder. ONE ACTION: possibilities everywhere."),
("tools",["ME"],"the tools are easier to reach than ever",ROOM+"Evening lamp light. The desk is neatly set up like a creator's corner: laptop, a smartphone on a small tripod, a round ring light, a microphone, headphones. ME stands beside the desk with a proud open-hand gesture presenting it. ONE ACTION: showing all the tools he has."),
("hands",["ME"],"but when everything is really in your hands",ROOM+NIGHT+"ME stands in the middle of the room holding a phone in one mitten hand and a laptop under the other arm, looking down at them with a lost uncertain face; the screens glow but nothing else happens. ONE ACTION: holding everything, unsure."),
("cross",["ME"],"you can't see any path that is yours",
 "A dark foggy open field at night under a navy sky. ME stands small in the centre at a crossroads where MANY wooden signposts point in every direction, every sign board is BLANK (no text). The paths fade into fog. ME looks around confused. ONE ACTION: lost at a crossroads."),
("roof",["ME"],"if that is you, this clip is for you",
 "A quiet rooftop at night above a sleeping city of small lit windows, a big golden moon and stars. ME sits alone on the rooftop ledge from behind three-quarter view, legs dangling, gazing at the city lights, gentle calm feeling. ONE ACTION: sitting quietly, ready to listen."),
("feed",[],"your feed is full of people who made it",PH+"a social media feed of stacked square picture posts: a shiny gold trophy, a stack of gold coins, a sparkling sports car, a big house. ONE ACTION: a feed of success."),
("shop",[],"selling online, a hundred thousand a month",PH+"one big picture post showing a tall pile of brown cardboard parcels next to a fat money bag with gold coins spilling out, and a rising arrow. ONE ACTION: online shop success."),
("viral",[],"making videos, famous in three months",PH+"a video post with a big play button, many red hearts floating up from it and a steep rising line chart beside it. ONE ACTION: a video going viral."),
("sleep",[],"let AI work, sleep at home and money keeps coming",PH+"a picture post: a cosy bed with someone-shaped lump under the blanket (no visible person, just the blanket shape) while gold coins rain down from a small smiling robot-head icon above the bed. ONE ACTION: passive income dream."),
("easy",["ME"],"it looks so easy you think, if they can, so can you",ROOM+"Evening lamp light. ME stands by the desk holding his phone in one hand and pumping his other fist up with a confident excited grin, sparkles in his eyes. ONE ACTION: getting fired up."),
("start",["ME"],"so you start",ROOM+NIGHT+"ME sits down at the desk and rolls up his navy suit sleeves, laptop open and glowing, determined face, a mug of coffee beside it. ONE ACTION: starting the work."),
("boxes",["ME"],"your first savings turn into three boxes of stock",ROOM+"Daytime soft light. ME stands next to THREE big brown cardboard boxes stacked on the floor, holding an EMPTY open orange piggy bank upside down, a single coin falling out. ME looks at the boxes hopefully. ONE ACTION: savings became stock."),
("mom",["ME"],"first month you sold two, one of them to your mother",ROOM+"Evening lamp light. ME kneels on the floor taping shut ONE small parcel that has a red heart sticker on it, with a tender bittersweet smile; behind him the three big boxes are still almost full. ONE ACTION: packing the only real order."),
("edit",["ME"],"your first video, edited until two in the morning",ROOM+NIGHT+"ME sits hunched at the desk in front of the glowing laptop showing a video editing timeline (coloured bars, no text), tired droopy eyes, an empty mug, a round wall clock whose hands point to two o'clock (no numbers). ONE ACTION: editing late into the night."),
("views",[],"seventeen people watched",PH+"a video post with a play button and under it a tiny eye icon and a VERY short grey bar; no hearts, almost empty. ONE ACTION: almost nobody watched."),
("shortcut",["ME"],"the AI tool you thought was a shortcut",ROOM+NIGHT+"ME leans in eagerly at the laptop; the screen shows the friendly round robot-head icon and a glowing arrow shaped like a shortcut jumping ahead. ME smiles with hope. ONE ACTION: hoping AI is the shortcut."),
("million",[],"a million other people use the same one",
 "Night view of a gigantic apartment building filling the whole frame, hundreds of identical small windows in a grid, EVERY window glows with the same blue laptop light and the same tiny robot-head icon. No people visible. ONE ACTION: everyone doing the same thing."),
("late",["ME"],"it feels like you came too late",
 "A city bus stop at dusk with warm street lights. ME stands at the stop with an outstretched mitten hand, as an orange city bus drives away from him to the side, dust puffs behind it. Sad face. ONE ACTION: just missed the bus."),
("path",["ME"],"the truth is you just saw the easy path along with a million others",
 "A wide dirt road at sunset seen from behind ME, the road is completely covered with thousands of footprints all going the same direction toward the horizon. ME stands at the start looking down at the crowded footprints. ONE ACTION: realising everyone took this road."),
("ceiling",["ME"],"the hardest night is not the tired one",ROOM+NIGHT+"ME lies on his back in bed under the ivory blanket, wide awake, eyes open staring at the ceiling, moonlight across the bed. ONE ACTION: can't sleep."),
("scroll",["ME"],"but the night you lie scrolling your phone",ROOM+NIGHT+"ME lies on his side in bed, face lit cold blue by the phone held close in both mitten hands, thumb scrolling, tired eyes. ONE ACTION: scrolling in bed at night."),
("friends",[],"seeing friends your age buy a car, buy a condo",PH+"two stacked picture posts: a shiny new car with a big red ribbon bow on it, and a modern tall condo building with a golden key. ONE ACTION: friends' big purchases."),
("knees",["ME"],"and quietly asking yourself, am I too slow, or not good enough",ROOM+NIGHT+"ME sits up in bed hugging his knees under the blanket, chin on his knees, the phone lying face-down beside him, small sad eyes, moonlight. ONE ACTION: quietly doubting himself."),
("fail",["ME"],"it feels like you failed",ROOM+NIGHT+"ME sits on the wooden floor leaning against the bed, slumped, looking down; crumpled paper balls scattered on the floor and a half-deflated orange balloon beside him. ONE ACTION: feeling like a failure."),
("summit",[],"the truth is you only see other people's endings",
 "A tall mountain peak glowing in golden sunrise light with a small orange flag planted on the summit, bright and triumphant, the lower slopes hidden in dark clouds below. No people. ONE ACTION: only the shining summit is visible."),
("window",[],"but never the nights they sat quietly like you are now",
 "Night street view of ONE small apartment window across the street glowing with a dim desk lamp; inside, a single tiny dark silhouette sits slumped alone at a desk, head down. Everything else dark navy and quiet. ONE ACTION: someone else's lonely night."),
("recipes",[],"ask ten rich people and you get ten recipes",
 "A wooden table seen from above with TEN different open recipe books and scrolls laid out, each with different plain picture diagrams (arrows, circles, stairs, coins) and NO text, warm lamp light. ONE ACTION: ten different formulas."),
("boats",[],"some do everything the same but end up in different places",
 "Evening river from above: two identical small orange paper boats float side by side, then the river splits into two branches and each boat takes a different branch toward a different glowing horizon. ONE ACTION: same start, different endings."),
("map",["ME"],"because life has no formula",
 "ME sits on the floor unfolding a large old paper treasure map in his mitten hands; the map has many winding dotted paths but NO X mark anywhere; ME looks at it with a soft accepting smile. ONE ACTION: a map with no answer."),
("horizon",["ME"],"and nobody knows what the destination will be",
 "A long winding country road at dusk disappearing into soft golden mist on the horizon, a few early stars. ME stands small on the road seen from behind, looking ahead. ONE ACTION: an unknown destination."),
("journey",["ME"],"the one thing you can surely hold is the journey",
 "The same country road at golden sunset, ME walking along it from the side, relaxed, one mitten hand raised catching a floating warm golden light like a firefly, gentle smile. ONE ACTION: holding the moment."),
("meal",["ME","HER"],"an ordinary meal with someone you love","Cosy small kitchen at evening, plain warm beige wall #E2C4A0 (NOT pink), warm hanging lamp. ME and HER sit across a small wooden table sharing simple bowls of rice and a pot of soup, both laughing warmly. ONE ACTION: a simple happy dinner."),
("car",["ME"],"the song you play on the ride home",
 "Inside a car at night seen from the side window: ME sits in the passenger seat with seatbelt on, white earphones in, eyes half closed peacefully, head resting on the window; warm city lights blur past outside. ONE ACTION: listening to music on the way home."),
("talk",["ME","PAL"],"the night you talk with a friend until you forget the time",
 "A small street-food table on a sidewalk at night under warm string lights, plastic stools. ME and PAL sit talking and laughing hard, empty bowls on the table, a round wall clock behind them with hands at late night (no numbers). ONE ACTION: laughing together late at night."),
("balcony",["ME"],"don't wait to be rich before you start living",ROOM+NIGHT+"ME puts his phone down on the desk and steps out through an open balcony door toward a beautiful starry night sky, one foot outside, arms opening, peaceful smile. ONE ACTION: stepping out to live."),
("rocket",["ME"],"in the end you may not reach the moon you hoped for",
 "Deep space: a small handmade orange-and-ivory pixel rocket with ME visible through its round window, flying upward toward a HUGE glowing golden moon that is still far away. Stars all around. ONE ACTION: flying toward the moon."),
("stars",["ME"],"but at least you are among the stars",
 "Deep navy space filled with countless twinkling golden and ivory stars and a soft pastel nebula. ME floats peacefully in the middle in his navy suit, arms open, eyes closed, gentle smile, the far moon glowing in the corner. ONE ACTION: floating among the stars."),
("orbit",["ME"],"with happiness throughout your short orbit",
 "Space: ME sits on top of a tiny round pixel planet, legs dangling, looking at the viewer with a warm content smile; a faint golden dotted orbit ring circles the little planet; stars and the big moon in the background. ONE ACTION: happily orbiting."),
]
assert len(SC)==40
reqs=[]
for i,(k,who,vo,sc) in enumerate(SC):
    pr=f"VO: '{vo}'. SCENE: {sc} {MOOD}{ONE}{cast(who)}{style}"
    open(f'prompts/{k}.txt','w').write(pr)
    q=json.loads(json.dumps(p0)); q['prompt']=pr; reqs.append({"index":i,"params":q})
json.dump({"keys":[s[0] for s in SC],"requests":reqs},open('batch.json','w'),ensure_ascii=False)
for g in range(0,40,8):
    json.dump({"requests":reqs[g:g+8]},open(f'b{g//8}.json','w'),ensure_ascii=False)
print(len(reqs), max(len(r['params']['prompt']) for r in reqs))
