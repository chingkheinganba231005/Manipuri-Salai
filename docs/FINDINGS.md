# Findings: Manipuri kinship as data

Seven yek salais, 772 yumnaks, one register from 2000, and what graph theory, simulation and neural networks can and cannot say about them.

## In short

| # | Finding | How sure |
|---|---|---|
| 1 | One yumnak in five (155 of 772) is listed under more than one yek, so the surname alone cannot settle who may marry | Strong. A separate 1982 register gave 134 |
| 2 | The yek rule stops only one of the four kinds of first cousin. The older mother's-side rules cover the rest | Strong as logic; the rates are simulated |
| 3 | Five generations back, most families likely have all seven yeks among their ancestors | Depends on the model's assumptions |
| 4 | Yumnaks recorded as crossing between yeks flow mostly out of Mangang and Khuman and into Angom and Moirang | Strong within this book; it is one author's account |
| 5 | "-lakpam / -rakpam" (controller of) names cluster in Mangang: 19, where size alone predicts 8 | Strong (corrected p = 0.004) |
| 6 | In public records, couples share a yek less often than chance | Moderate; small sample |
| 7 | A neural network cannot tell your yek from your surname, but it is good at fixing misspelled ones | Clear for the first part; modest gain for the second |

I found no earlier published count or test of 1, 4, 5 or 6. The search was not exhaustive, so treat "new" as "new as far as I could find".

## The data

The source is N. Monihar and Leihou Nunghou Shangland, [*Sagei Salai Apoklon*](https://archive.org/details/in.ernet.dli.2015.467297) (2000), read page by page from the scan. It prints a roll of yumnaks for each yek and then lists yumnaks that "entered" (*changkhiba*) another yek.

- 837 roll entries. All seven totals match the book's own numbering: Mangang 256, Khuman 176, Luwang 105, Moirang 100, Angom 96, Chenglei 62, Khaba-Nganba 42.
- 210 printed crossings, or 209 after removing one that is printed twice. One of the 209 names is illegible, but its two yeks are clear.
- 147 roll entries are marked as uncertain readings.

Checks on the transcription:

- 93 of the 100 names on Wikipedia's Luwang list have a close match in our Luwang roll. That list may draw on the same book, so this tests the reading, not the book.
- [*Meetei Law and Usage*](https://archive.org/details/in.ernet.dli.2015.461292) quotes different counts per yek (230, 100, 194, 112, 121, 56, 66 for Mangang, Luwang, Khuman, Angom, Moirang, Khaba-Nganba, Chenglei). They track ours closely (r = 0.98).
- The same book places Konsam in the same five yeks and Kongpam in the same two. Yumnam Aboy Singh places Usham in the same four.

## 1. One yumnak in five sits in more than one yek

| Yeks listed | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Yumnaks | 617 | 110 | 32 | 8 | 4 | 1 |

Chongtham is listed under six yeks. Aheibam, Konjengbam, Konsam and Thangjam are listed under five. Two different yumnaks picked at random share a listed yek 28% of the time, so a different surname is no guarantee either.

*Meetei Law and Usage* gives a strict reading for these names: a Konsam may not marry into any of the five yeks that contain Konsams. Read that way, a Chongtham could marry only into Mangang.

**Use:** this is why the tool shows every listed yek and a question to ask at home, and never a bare yes or no.

## 2. The yek rule stops one kind of first cousin in four

Yek passes from father to child. Seen from the man's side:

| First cousin | Their yek | Rule that stops the marriage |
|---|---|---|
| Father's brother's child | Always his own | Yek-thoknaba |
| Mother's sister's child | Depends on whom the aunt married | Mungnaba |
| Mother's brother's child | Always his mother's | Hodson's 1908 rule: a man does not marry into the clan his mother came from |
| Father's sister's child | Depends on whom the aunt married | None of these, unless the mother's-yek rule also counts the bride's mother |

Simulated (400 people per generation, 12 generations, 24 runs, random partners within the rules):

| Rules kept | Couples who are first cousins or closer | Partners still open |
|---|---|---|
| None except siblings | 20.1 per 1,000 | 99.5% |
| Yek | 18.0 | 79.1% |
| Yek + mungnaba | 12.4 | 77.8% |
| Yek + mungnaba + man's mother's yek | 7.2 | 61.4% |
| Yek + mungnaba + both mothers' yeks | 0 | 49.2% |
| Yek + the 1908 bans between certain yeks | 18.6 | 67.0% |

The yek rule alone lowers the rate only a little, because closing off a fifth of partners makes the remaining cousins likelier picks. Mungnaba is the cheapest addition: it removes a third of the remaining close-kin couples and closes off about 1% more partners.

Limits: real people avoid cousins they know, so true rates are likely lower. Some sources add *ee-mungnaba*, a ban on blood kin counted over three generations, which may cover the last two rows. In Andro, *Meetei Law and Usage* says cross-cousin marriage is not prohibited. This is not medical advice.

## 3. Five generations back, all seven yeks

If each marriage crosses yeks and each yek's share of people follows its share of yumnaks, the chance that all seven yeks appear among a person's ancestors is:

| Generations back | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| Ancestors | 8 | 16 | 32 | 64 | 128 |
| Chance of all seven | 2% | 35% | 82% | 98% | >99.9% |

It assumes marriages across the whole valley and no ancestor appearing twice. Families that married within one village would take longer. The number of yumnaks in a yek is also only a stand-in for its number of people.

## 4. The crossing network

| From \ to | Mangang | Luwang | Khuman | Angom | Moirang | Khaba-Ng. | Chenglei | **Out** |
|---|---|---|---|---|---|---|---|---|
| Mangang | | 13 | 11 | 19 | 11 | 3 | 10 | **67** |
| Luwang | 2 | | 4 | 6 | 7 | 4 | 4 | **27** |
| Khuman | 7 | 6 | | 16 | 15 | 6 | 7 | **57** |
| Angom | 0 | 0 | 1 | | 7 | 3 | 3 | **14** |
| Moirang | 1 | 0 | 3 | 1 | | 3 | 0 | **8** |
| Khaba-Nganba | 0 | 7 | 2 | 2 | 1 | | 5 | **17** |
| Chenglei | 0 | 0 | 4 | 10 | 2 | 3 | | **19** |
| **In** | **10** | **26** | **25** | **54** | **43** | **22** | **29** | **209** |

- The flows are far more one-directional than chance allows (imbalance 133, against 51 expected; p = 0.00005).
- Part of this follows the order in which the book lists the yeks: 157 crossings run in book order. After allowing for that, differences between yeks remain (bootstrap p = 0.0025), with Mangang and Khuman still the main sources, and Angom and Moirang still the main destinations.
- 85% of crossing names also appear in the source yek's own roll and 35% in the destination's, against 10% in an unrelated yek's.

This describes where one author recorded names as moving. It says nothing about rank, or about who came first.

**What did not hold up.** *Meetei Law and Usage* says there were first three salais, with Angom and Moirang branching from Mangang, and Khaba-Nganba and Leishangthem from Luwang. If so, crossings might be denser inside those groups. The traditional grouping ranked 8th of all 70 possible ones (p = 0.11), which is not significant. Its Luwang branch does match the best-scoring grouping exactly, but that was noticed afterwards. The tradition is neither confirmed nor contradicted.

## 5. Surnames that carry an old job

Yumnam Aboy Singh ([2013](http://www.languageinindia.com/oct2013/aboymeiteisurnames.pdf)) explains the ending *-lakpam* as "controller": Keithellakpam controlled the market, Khundrakpam a village, Khwairakpam the king's people.

| Yek | Names found | Predicted by size |
|---|---|---|
| Mangang | **19** | 8.0 |
| Moirang | 5 | 3.1 |
| Angom | 1 | 3.0 |
| Chenglei | 1 | 1.9 |
| Khuman | 0 | 5.5 |
| Luwang | 0 | 3.3 |
| Khaba-Nganba | 0 | 1.3 |

The Mangang cluster holds after correcting for the 70 yek-and-ending pairs tested (p = 0.004), without uncertain readings, and after merging spelling variants. One plausible reading is that offices were given within the ruling Ningthouja line. Moirang, a former kingdom, has most of the rest. The numbers alone cannot prove the reason.

## 6. Marriages in public records

A married Meitei woman's formal name records both families: *natal yumnak* Ningol *marital yumnak* Ongbi. A program read 3,635 public documents (mostly Manipur Gazettes on archive.org) and found 220 distinct marriages in 61 of them. Both yumnaks are in the register for 178.

| Test | Found | Expected if couples were random | p |
|---|---|---|---|
| Couples whose yumnaks share any listed yek | 65 of 178 | 79.7 | 0.005 |
| Same yek, where each yumnak has only one | 11 of 68 | 17.3 | 0.036 |
| Couples across the pairs Hodson listed as banned in 1908 | 8 | 8.9 | 0.88 |

The second result is borderline. It moved between 0.036 and 0.063 as documents and a few spelling variants were added. The 11 same-yek couples may reflect families that this register places in a different yek, the seventh-generation exception, or a relaxed rule. The records show no sign that people still avoid the 1908 pairs, but the sample is small.

**Privacy:** given names were used only in memory to remove reprints. Surname pairs are not published, only yek-level totals, so nobody can use this to point at a family.

## 7. What neural networks could and could not do

**Guessing a yek from a surname: no.** With look-alike names kept out of training, the best model averages 21% across the seven yeks, where chance is 14% (p = 0.025). A character neural network did worse than simple letter counts (28% against 32% before that correction). No one should use software to decide a family's yek.

**Fixing spellings: yes.** Yumnaks have many romanised spellings. A 26,616-parameter network, trained only on made-up misspellings, runs inside the tool in the browser.

| Matcher | 49 misspellings from scanned documents, first guess right | In the top five | 800 made-up misspellings, first guess right |
|---|---|---|---|
| Plain letter matching | 86% | 96% | 62% |
| Neural | 94% | 100% | 81% |
| Both together (used in the tool) | 96% | 100% | 81% |

The 49 were collected by hand with help from letter matching, so they are not a neutral test, and the gap on them is only a few names. The large gap on made-up misspellings partly reflects training on the same kind of error.

## Where the sources disagree

- **Luwang × Khuman.** Hodson (1908), a [2019 study](https://journals.dbuniversity.ac.in/ojs/index.php/jneic/article/download/609/584) and the [Imphal Times](https://www.imphaltimes.com/articles/marriage-it-s-rules-and-practices-in-meitei-society/amp/) say they do not marry. Page 29 of the 2000 register seems to list the pair as allowed.
- **Angom × Moirang.** Hodson records a ban and *Meetei Law and Usage* a pact involving Moirang Anouba. The 2000 register seems to allow it.
- **Angom × Khaba-Nganba, Angom × Luwang, Moirang × Khaba-Nganba.** Hodson only, among the sources read here.

## Limits that apply to everything

1. The register is one book. Families know their own yek better than any list.
2. The scan was read by machine, including the Meiteilon passages on who may marry. **A fluent reader should check page 29 and the uncertain names before this is quoted as settled.**
3. Meitei Bamon and Meitei Pangal families, and the hill communities' own clan systems, are outside this data.
4. Nothing here supports claims about which yek or community is older, higher or more indigenous.

## Next steps worth doing

- Have two or three elders or *maiba/maichou* scholars check the register. The tool gives anyone a correction note to copy.
- Transcribe a second register, such as Sairem Neelbir's [*Erat Thouram Thounirol Lairik*](https://archive.org/details/in.ernet.dli.2015.466642) (2004), and publish where the two disagree.
- Digitise the pee-tinnaba pairs in *Meetei Law and Usage*, Appendix VI. The scan is too garbled to use safely, and these are the rules most likely to be forgotten.

## Other sources

T. C. Hodson, [*The Meitheis*](https://archive.org/details/in.ernet.dli.2015.39851) (1908). [Yek Salai](https://en.wikipedia.org/wiki/Yek_Salai) and [Yumnak](https://en.wikipedia.org/wiki/Yumnak) on Wikipedia. Meitei Bamon yumnaks partly from [this blog list](https://gopalakri.blogspot.com/2013/01/manipuri-brahmin.html).
