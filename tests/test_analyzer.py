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

def test_contextual_language_signals_capture_reflection():
    a=analyze('I keep thinking about whether I am doing enough. I compare myself to other people and feel behind, but a walk makes me feel lighter.')
    assert a['emotions']['self_doubt']['score'] > 0
    assert a['emotions']['overwhelm']['score'] > 0
    assert a['emotions']['relief']['score'] > 0
    assert a['language_profile']['cognitive_style'] == 'tentative'
