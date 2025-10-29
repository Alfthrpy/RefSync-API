
import bibtexparser
from utils.parse_bibtex import parse_bibtex_entry_to_mendeley
bibtext = """
@article{Saputra2024,
   abstract = {The development of teaching materials based on Artificial Intelligence assisted by the Solar System Scope application for the solar system topic in Grade VI at SDN 05 Indralaya uses the ADDIE model. It aims to develop teaching materials on the solar system topic by achieving valid and practical levels of the developed materials. Data were collected through interviews, observations, documentation, and questionnaires. The research results show that the material validity reached 97.22%, categorized as very valid, and the media validity reached 95%, also categorized as very valid. The assessment from the trial of the developed teaching materials obtained an average of 95.5%, falling into the very valid category. The high scores from expert evaluations and trials indicate that the developed teaching materials are feasible and can be applied in school learning.},
   author = {Mistaf Agung Saputra and Suratmi and Esti Susiloningsih},
   doi = {10.61277/ije.v3i2.209},
   issue = {2},
   journal = {IJE : Interdisciplinary Journal of Education},
   month = {7},
   pages = {100-112},
   publisher = {Sumber Belajar Sejahtera},
   title = {Developing AI-Based Teaching Materials with Solar System Scope for Elementary Education},
   volume = {3},
   year = {2024},
}

"""


entry = bibtexparser.loads(bibtext).entries[0]
mendeley_json = parse_bibtex_entry_to_mendeley(entry)
print(mendeley_json)
