"""
Hand-written background on country pairs, shown as "Background context".
It is not fetched from any source, so it can go out of date.
"""

from services.countries import pair

# One entry per pair. No figures here: numbers must come from the agents.
KNOWN_CONTEXTS = {
    pair('north korea', 'usa'):
        'KNOWN CONTEXT: No diplomatic relations. North Korea has an active nuclear weapons '
        'programme with multiple ICBM tests. Maximum US sanctions are in '
        'place. The Korean War never formally ended. One of the most hostile '
        'bilateral relationships globally.',
    pair('russia', 'ukraine'):
        'KNOWN CONTEXT: Russia launched a full-scale invasion of Ukraine in February 2022 '
        'and the war is ongoing, with heavy casualties. Western sanctions on '
        'Russia; NATO states supply weapons to Ukraine. This is an active '
        'armed conflict.',
    pair('israel', 'iran'):
        "KNOWN CONTEXT: No diplomatic relations. Iran's Supreme Leader publicly calls for "
        'the elimination of Israel. Iran arms Hamas, Hezbollah and '
        'Palestinian Islamic Jihad as proxies. In April 2024 Iran launched '
        'its first direct missile and drone attack on Israeli territory and '
        'Israel retaliated with strikes on Isfahan. Israel has repeatedly '
        'struck Iranian assets in Syria and Lebanon. Iran has enriched '
        'uranium to 60% and Israel has threatened strikes on Natanz and '
        'Fordow.',
    pair('brazil', 'argentina'):
        'KNOWN CONTEXT: The two largest economies in South America and founding members of '
        'Mercosur (1991), with deep economic integration and shared regional '
        'governance. Political differences between the governments create '
        'friction over the Mercosur-EU deal and regional economic policy. No '
        'military rivalry, border disputes or active conflict: cooperative '
        'economic partners with current political divergence, not rivals.',
    pair('france', 'germany'):
        'KNOWN CONTEXT: Founding axis of the European Union and NATO allies since 1955, the '
        'most economically integrated relationship in Europe. The Aachen '
        'Treaty (2019) deepened cooperation on defence, foreign policy and '
        'culture. Friction points: EU fiscal rules, energy policy (France '
        'pro-nuclear, Germany post-nuclear) and defence spending priorities. '
        'No border disputes and no military tension; negative media tone '
        'reflects institutional disagreement, not conflict.',
    pair('north korea', 'south korea'):
        'KNOWN CONTEXT: Technically at war since 1950: the Korean War ended in an armistice, '
        'not a peace treaty. North Korea regularly conducts ICBM and SLBM '
        'tests, including launches toward the East Sea. The DMZ is one of the '
        'most heavily militarised borders. No civilian contact. North Korea '
        'demolished the inter-Korean liaison office in 2020 and declared '
        'South Korea a principal enemy state in 2023. UNSC Chapter VII '
        'sanctions (Resolution 1718 onwards) block trade.',
    pair('cuba', 'usa'):
        'KNOWN CONTEXT: US embargo since 1962, under the Helms-Burton Act framework; only '
        'limited trade under agricultural exemptions. No diplomatic relations '
        'for most of the Cold War. Obama-era normalisation was reversed by '
        'Trump, with partial concessions on remittances under Biden. The USA '
        'designates Cuba a State Sponsor of Terrorism.',
    pair('india', 'pakistan'):
        'KNOWN CONTEXT: Nuclear-armed rivals that have fought three major wars. Ongoing '
        'Kashmir territorial dispute, ceasefire violations at the Line of '
        'Control and allegations of state-sponsored terrorism. No normalised '
        'trade.',
    pair('india', 'china'):
        'KNOWN CONTEXT: Ongoing border dispute along the Line of Actual Control. The 2020 '
        'Galwan Valley clash killed soldiers on both sides. Economic rivalry '
        'is growing. Both are nuclear-armed.',
    pair('usa', 'iran'):
        'KNOWN CONTEXT: No diplomatic relations since 1979. Maximum sanctions and scrutiny '
        "of Iran's nuclear programme. The US killed General Soleimani in "
        '2020. Proxy conflicts across the Middle East. Highly adversarial.',
    pair('china', 'taiwan'):
        'KNOWN CONTEXT: China claims Taiwan as its territory. Regular PLA exercises around '
        'Taiwan; the USA sells Taiwan weapons. Intelligence agencies assess a '
        'significant risk of military conflict.',
    pair('saudi arabia', 'iran'):
        'KNOWN CONTEXT: Regional rivals for Middle East influence, with proxy conflicts in '
        'Yemen, Syria and Lebanon. Relations ruptured in 2016 and were '
        'partially restored through China in 2023.',
    pair('usa', 'canada'):
        'KNOWN CONTEXT: Close allies with one of the largest bilateral trade relationships '
        'in the world. NATO partners with shared defence through NORAD.',
    pair('greece', 'turkey'):
        'KNOWN CONTEXT: NATO allies and historical rivals. Aegean territorial disputes, '
        'Cyprus divided since 1974, recurring aerial incidents and competing '
        'Eastern Mediterranean claims.',
    pair('russia', 'china'):
        'KNOWN CONTEXT: Strategic partnership deepened after the 2022 Western sanctions on '
        "Russia; Xi and Putin declared a 'no limits' partnership in February "
        "2022. China is Russia's largest trading partner: Russia supplies "
        'energy, China supplies electronics, machinery and dual-use goods. '
        'Historical tensions over the Russian Far East and Central Asia are '
        'currently managed. Not hostile to each other.',
    pair('usa', 'saudi arabia'):
        'KNOWN CONTEXT: Built on an oil-for-security understanding since 1945. The USA is '
        "Saudi Arabia's main security guarantor and arms supplier; Saudi "
        'Arabia is a key oil supplier and OPEC swing producer. Friction: the '
        'Khashoggi killing, OPEC+ coordination with Russia, and Saudi '
        'normalisation talks with Israel. Low UN voting alignment reflects '
        'bloc voting and does not define the relationship.',
    pair('nigeria', 'south africa'):
        "KNOWN CONTEXT: Africa's two largest economies and African Union partners. Tensions "
        'over xenophobic attacks on Nigerian migrants in South Africa and '
        'rivalry for continental leadership. No military conflict or '
        'sanctions. Boko Haram is a Nigerian domestic issue, not a bilateral '
        'trigger.',
    pair('iran', 'russia'):
        'KNOWN CONTEXT: Deepened significantly after 2022: Iran supplied Shahed-136 drones '
        'used in Ukraine, the two share anti-Western alignment, and Russia '
        "built Iran's Bushehr nuclear plant. Trade is growing but limited by "
        'sanctions on both. Strategic partners, not hostile to each other.',
}


# Date (YYYY-MM-DD) a person last checked a pair's background against sources,
# keyed like KNOWN_CONTEXTS. A pair without an entry shows "not yet reviewed".
LAST_REVIEWED: dict = {}
