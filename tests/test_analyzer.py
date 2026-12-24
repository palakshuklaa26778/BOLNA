from backend.nlp.analyzer import analyze

def test_negation_changes_emotion():
 a=analyze('I am happy.')
 b=analyze('I am not happy.')
 assert a['emotions']['happiness']['score'] > b['emotions']['happiness']['score']

def test_features_are_real_counts():
 a=analyze('Maybe I should study, but maybe I need to rest.')
 assert a['psycholinguistic']['tentative']['count']==2
 assert a['psycholinguistic']['contrast']['count']==1
 assert a['lexical']['total_words']>0
