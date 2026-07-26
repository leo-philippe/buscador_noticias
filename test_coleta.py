import sys
sys.path.insert(0, ".")

from collectors.rss_collector import collect_rss
from collectors.guardian_api import collect_guardian
from collectors.nexo_sitemap import collect_nexo
from classifiers.keyword_filter import keyword_filter

print("Coletando RSS...")
rss = collect_rss()
print("  RSS:", len(rss), "artigos")

print("Coletando Guardian...")
guardian = collect_guardian()
print("  Guardian:", len(guardian), "artigos")

print("Coletando Nexo...")
nexo = collect_nexo()
print("  Nexo:", len(nexo), "artigos")

all_articles = rss + guardian + nexo
print("Total coletado:", len(all_articles))

print("\nFiltrando por keywords ENEM...")
relevant, discarded = keyword_filter(all_articles)
print("  Relevantes:", len(relevant))
print("  Descartados:", len(discarded))

print("\nAmostra de artigos relevantes:")
for a in relevant[:8]:
    print(" ", a["fonte"].ljust(20), a["titulo"][:65])
