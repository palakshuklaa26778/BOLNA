import re, math
from collections import Counter
from datetime import datetime

CATEGORIES = {
 'causal':['because','therefore','hence','since','consequently'],
 'contrast':['but','however','although','whereas','nevertheless'],
 'tentative':['maybe','perhaps','possibly','somehow'],
 'certainty':['definitely','certainly','absolutely','undoubtedly'],
 'absolutist':['always','never','everything','nothing','everyone','nobody'],
 'self_reference':['i','me','my','myself','mine'],
 'social':['we','us','they','friends','friend','family'],
 'obligation':['should','must','need to','have to'],
 'negation':['not','never','neither','hardly','cannot',"can't","don't","isn't","wasn't"],
}
EMOTIONS = {
 'happiness':['happy','happier','joy','joyful','good','great','love','grateful','glad','smile','proud','relieved'],
 'sadness':['sad','cry','cried','crying','down','hurt','grief','empty','upset','miserable','disappointed'],
 'anger':['angry','mad','furious','annoyed','irritated','hate','frustrated','rage'],
 'anxiety':['anxious','anxiety','worried','worry','nervous','afraid','scared','panic','overthinking','uneasy'],
 'stress':['stress','stressed','pressure','overwhelmed','exhausted','deadline','burnout','tired'],
 'loneliness':['lonely','alone','isolated','ignored','left out','miss someone'],
 'hope':['hope','hopeful','wish','optimistic','better','looking forward'],
 'uncertainty':['maybe','perhaps','possibly','unsure','uncertain','confused','somehow'],
 'calmness':['calm','peaceful','relaxed','settled','quiet','content'],
 'excitement':['excited','exciting','thrilled','amazing','eager','yay','wow'],
}
STOP=set('the a an and or of to in on for with is are was were be been being it this that i me my we you he she they them as at by from'.split())
NEG=set(['not','never','no','cannot',"can't","don't","isn't","wasn't","didn't"])

def tokenize(text): return re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text.lower())
def sentences(text): return [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', text.strip()) if s.strip()]
def phrase_count(text, phrase): return len(re.findall(r'(?<!\w)'+re.escape(phrase)+r'(?!\w)', text.lower()))

def analyze(text):
    words=tokenize(text); n=len(words); sents=sentences(text)
    counts=Counter(words); unique=len(counts)
    content=[w for w in words if w not in STOP and len(w)>2]
    bigrams=Counter(zip(content,content[1:]))
    cats={}
    low=text.lower()
    for cat,terms in CATEGORIES.items():
        c=sum(phrase_count(low,t) for t in terms)
        cats[cat]={'count':c,'proportion':round(c/max(n,1),4)}
    emotions={}
    for emo,terms in EMOTIONS.items():
        score=0.0; evidence=[]
        for i,w in enumerate(words):
            for term in terms:
                if ' ' not in term and w==term:
                    negated=any(x in NEG for x in words[max(0,i-3):i])
                    score += -0.6 if negated else 1.0
                    evidence.append(('not ' if negated else '')+term)
            # phrase terms handled below
        for term in [t for t in terms if ' ' in t]:
            c=phrase_count(low,term); score+=c; evidence += [term]*c
        confidence=min(abs(score)/(max(2,n/12)),1.0)
        emotions[emo]={'score':round(max(score,0),3),'confidence':round(confidence,3),'evidence':evidence[:5]}
    top=Counter(content).most_common(12)
    repeated_phrases=[{'phrase':' '.join(k),'count':v} for k,v in bigrams.most_common(8) if v>1]
    avg_sent=round(n/max(len(sents),1),2)
    lexical=round(unique/max(n,1),3)
    return {
      'generated_at':datetime.utcnow().isoformat()+'Z',
      'lexical':{'total_words':n,'unique_words':unique,'vocabulary_diversity':lexical,'top_words':[{'word':w,'count':c} for w,c in top], 'repeated_phrases':repeated_phrases},
      'syntax':{'sentence_count':len(sents),'average_sentence_length':avg_sent,'questions':text.count('?'),'exclamations':text.count('!'),'fragments':sum(1 for s in sents if len(tokenize(s))<4)},
      'psycholinguistic':cats,'emotions':emotions,
      'disclaimer':'These are language-based estimates from your writing, not a medical or psychological diagnosis.'
    }
