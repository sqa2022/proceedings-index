import unittest
from urllib.parse import urlparse, parse_qs
from verify import extract, url

class ProceedingsChecks(unittest.TestCase):
    def test_reserved_characters(self):
        q = 'C++ & data / analysis + λ'
        parsed = urlparse(url(q))
        self.assertEqual(parsed.netloc, 'api.crossref.org')
        params = parse_qs(parsed.query)
        self.assertEqual(params['query.bibliographic'], [q])
        self.assertEqual(params['filter'], ['type:journal-article,type:proceedings-article'])
        self.assertEqual(params['rows'], ['5'])
        self.assertEqual(set(params['select'][0].split(',')), {'DOI','title','URL','container-title','issued','type'})

    def test_empty_query(self):
        with self.assertRaises(ValueError):
            url('   ')

    def test_no_hits(self):
        self.assertEqual(extract({'message':{'total-results':0,'items':[]}}), (0,[]))

    def test_same_title_different_dois(self):
        items = [{'title':['Shared title'], 'DOI':'10.1234/'+k} for k in ['a','b']]
        total, hits = extract({'message':{'items':items,'total-results':80}})
        self.assertEqual(total,80)
        self.assertEqual([x['doi'] for x in hits], ['10.1234/a','10.1234/b'])

    def test_missing_field_must_not_shift_a_doi(self):
        items = [{'title':['Paper one']}, {'title':['Paper two'],'DOI':'10.1234/2'}]
        with self.assertRaises(KeyError):
            extract({'message':{'items':items,'total-results':2}})

    def test_malformed_doi(self):
        with self.assertRaises(ValueError):
            extract({'message':{'items':[{'title':['A'],'DOI':'not-a-doi'}],'total-results':1}})
