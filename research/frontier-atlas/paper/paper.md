---
title: "Why Empires Return"
subtitle: "Geographic reach, fiscal competition, and the durability of political unity in China and Europe"
author: "Atlas Worlds research working paper"
lang: en-US
fontsize: 11pt
geometry: margin=1in
colorlinks: true
linkcolor: teal
urlcolor: teal
header-includes:
  - \usepackage{xurl}
---

# Abstract

Why did political unity repeatedly return in China while territorial consolidation in Europe more often stopped at the regional scale? We use a sequence of paired simulations to distinguish the formation of an empire, its absorption of local revenue, and its survival after a crisis. We begin with a computational audit of Ko, Koyama, and Sng’s frontier model. Their working paper’s numerical example is reproducible under an inferred damage convention, but its stated no-threat two-state solution admits a profitable large deviation under its own collapse rule. We then combine mapped geography with mechanisms drawn from research on fiscal state formation, hydraulic cooperation, uneven sovereignty, and dynastic legitimacy. Terrain-weighted travel slows consolidation on both maps and especially in Europe under the same northern pressure. The regional gap reverses in a sensitivity run that equalizes median route costs and rescales threat travel with them. Reinvestment expedites consolidation, but its effect is present on both maps. Floods and epidemics increase turnover under the cascade rules. Fiscal integration takes time, while recognition awarded after unification mainly extends the life of unity. These are comparative results from synthetic histories. They narrow the mechanisms worth testing against historical evidence.

**Keywords** Political fragmentation, state formation, fiscal capacity, geography, China, Europe, computational historical sociology.

# 1. Introduction

The long-run contrast between China and Europe concerns the recurrence of unity as much as the initial formation of large states. China experienced centuries of division, competing dynasties, and sharp reversals. Europe also produced durable regional kingdoms and composite monarchies. Yet China repeatedly returned to unified rule across a large agrarian core, while European consolidation more often stopped short of continental unity. Ko and Sng’s count, reported by Ko, Koyama, and Sng, puts the covered Chinese territory under one ruler in 1,007 of the 1,800 years from CE 1 to 1800. The European series used in their working paper reports 37 states in 600, 61 in 900, and 114 in 1300. These counts depend on the study boundaries and on how independent, subordinate, and composite jurisdictions are coded. We use them to motivate questions about duration, recurrence, and scale rather than as calibrated targets.

Ko, Koyama, and Sng (2018) associate a concentrated, severe frontier threat with imperial viability and a set of threats from several directions with a greater role for separate states. Their argument explains why an already established political arrangement can finance protection. The history of Qin introduces a further question. A state consolidated its own fiscal and administrative resources, gained territory over generations, and finally eliminated several rivals in rapid succession. The empire that resulted proved short-lived. A theory that determines which regime is fiscally viable at one point in time has to be extended to explain that sequence.

We therefore distinguish three outcomes. **Formation** concerns the transition from many rulers to one. **Integration** concerns the conversion of political control into recurring revenue. **Durability** concerns the survival of unity after the first period of crisis, and whether a successor can restore it after breakup. The central empirical comparison throughout the paper is between runs that share a map and a sequence of shocks. We change a specified institution or constraint and examine the resulting difference. Comparisons across the two maps provide a second test of whether the same mechanism produces different outcomes on different physical landscapes.

# 2. Mechanisms in historical perspective

## 2.1 Frontier geography and political competition

Ko, Koyama, and Sng treat the direction of external danger and the difficulty of projecting power as determinants of the cost of rule. A concentrated threat can reward combined resources, while several threatened fronts can make regional defense useful. Historically, a steppe frontier was a shifting political relationship. Nomadic confederations and agrarian states traded, bargained, and periodically consolidated, and the capabilities of both sides varied (Barfield 1989). In the model, a northern or distributed pressure field is a counterfactual input. It does not purport to reconstruct which frontier actor was present in a given year.

Tilly (1985, 1990) makes competition a source of organizational change. War making against external rivals, state making against internal competitors, protection, and extraction can reinforce one another. Tax collection, credit, armed capacity, and bargains with local elites develop under pressure, with different costs and opportunities in capital-intensive and coercion-intensive settings. Hui (2005) places this feedback beside the possibility that rivals form or fail to sustain balancing coalitions. Competition can therefore preserve multiple capable states or produce a widening advantage for a single contender.

Qin illustrates why the timing of these changes matters. Kiser and Cai (2003) emphasize interstate competition and the development of bureaucratic institutions. Qin’s annexation of Ba and Shu in 316 BCE added a resource base well before its conquests of the six rival kingdoms in 230–221 BCE. Sichuan’s development, including irrigation, mattered to what could be drawn from the basin. The eventual speed of conquest followed a long accumulation of resources and capacity. The rapid collapse of the Qin dynasty and the Han reconstruction of empire distinguish the loss of a ruling house from the disappearance of an institutional template for empire (Lewis 2007; von Glahn 2016; Pines 2009, 2012).

Other episodes show why conquest is only one political outcome. The Sui inherited a northern state and conquered Chen in 589 (Wright 1978). The Mongols and Southern Song acted against Jin before the Mongols completed their conquest of Song (Rossabi 1988). The Qing incorporated commanders, troops, and administrators amid Ming collapse, and consolidation continued well beyond the capture of Beijing (Wakeman 1985). Roman expansion in Italy combined conquest with differentiated alliance obligations and eventually citizenship (Mouritsen 1998). Castile and Aragon illustrate union under a crown with distinct laws and institutions (Elliott 1992). These histories motivate separate indicators for alliances, territorial control, and fiscal integration.

## 2.2 Rivers, extraction, and uneven rule

Wittfogel (1957) put water control at the center of an explanation of concentrated state authority. We use a narrower proposition: some waterworks generate benefits across jurisdictions, and their financing may require institutions larger than the community that builds them. Local cooperation, agreements between jurisdictions, and a common treasury are all possible arrangements. Ostrom’s (1990) work on collective governance gives reason to model successful cooperation without presuming a unified sovereign.

A river can carry grain, impose maintenance costs, and distribute flood losses to communities that did not control upstream decisions. These channels can have different political effects. The Yellow River and the Grand Canal therefore motivate separate hypotheses about flood control and transport. European water boards likewise show that durable coordination can arise below the scale of a kingdom. We let successful agreements create networks of cooperation and retain a separate definition of territorial consolidation.

Scott’s (2009) account of uneven state reach suggests that taxable agrarian corridors and remote local communities may fall under very different degrees of control. Wolters’s (1999) discussion of the Southeast Asian mandala supplies a comparative vocabulary for overlapping allegiances, used here as an analogy rather than as a common institutional label for Europe and China. A ruler may receive tribute before exercising direct administration, and a territorial gain may fail to generate dependable revenue. Our comparisons separate an immediate change in tax authority, a gradual change under an exclusive border, and gradual incorporation with limited overlapping receipts.

## 2.3 Disaster and dynastic recognition

Floods and epidemics vary greatly in geographical reach, timing, and documentation. The lower Yellow River record is shaped by changes in sediment, farming, and engineering, and flood frequency varied markedly over time (Chen et al. 2012; Yu et al. 2023). Blöschl et al. (2020) identify multiple European flood-rich periods with different regional footprints. The sources support comparisons of clustered and differently scaled events rather than a single continent-wide flood rate.

The European plague record contains thousands of georeferenced outbreak reports associated with recurrent waves (Schmid et al. 2015). One study of late Qing China records 1,402 epidemic incidents from 1841 to 1911. A longer Chinese catalogue includes varied illnesses and uneven documentation over more than two millennia. These counts do not define the same event and cannot establish that either region was intrinsically more exposed. Genetic evidence places an important early fourteenth-century outbreak in central Eurasia, while the later Chinese history of plague includes the nineteenth-century epidemic documented by Benedict (1996). We model hypothetical demographic losses and recovery, with no transmission process or calibrated pathogen behavior.

Pines (2009, 2012) argues that the ideal of a unified realm could endure through actual fragmentation. This suggests a distinction between the survival of an incumbent and the recognition attached to reestablishing common rule. Effective relief and fiscal order can sustain cooperation. Repeated crises, unresolved hardship, defeats, and succession can make a ruling house less credible. We represent recognition as a contingent stock whose fiscal and political effects can be switched off and whose erosion can be varied independently. The implementation awards recognition only after the first unity, so it can explain retention and return under its rules rather than the first formation of an empire.

# 3. Research design

The package has three layers. The first reproduces a numerical example and audits a candidate equilibrium from the working paper. The second uses fixed arrangements to study viability, hydrological agreements, and the capacity of two rival treasuries to survive. The third allows political units to form, fragment, absorb districts, and reunify in runs of up to 2,000 synthetic years. Each layer answers a distinct question. We do not pool the layers into a single estimate.

We build physical maps from HydroBASINS catchments, a Natural Earth coastline, and WorldClim terrain and climate summaries. The historical-seat grid and the catchment experiments use different spatial abstractions. In the dynamic runs, 1,002 European and 558 Chinese study-window catchments are aggregated to 12 geographic districts per map. This common resolution permits controlled comparisons and places a strict ceiling on simulated fragmentation. It cannot reproduce the historical count of dozens of European states. Area and environmental productive potential provide a population proxy. Modern climate and terrain indices do not measure historical crop yields, fiscal capacity, or population. Regional pressure directions are synthetic frontier profiles, with a common total before spatial attenuation and political response.

The paired design borrows a reproducible workflow from Menefee’s *Coast or Herds?* project. A draw provides a starting political partition, physical landscape, and event history. The relevant policy alternatives see the same draws and starting conditions. The experiments vary coalition support, reinvestment, flood and epidemic shocks, how territory becomes taxable, the cost of reach, and the strength and erosion of recognition. The sequence was exploratory and evolved in response to anomalies. An out-of-seed geography stress test expands the range of draws. It remains an internal sensitivity check rather than a validation against independent history.

# 4. Results

## 4.1 Reproducing the frontier benchmark

The audit concerns the June 2014 working paper, whose section and appendix numbering we use. The published journal article is cited for the research program. Recomputing Appendix A.6 matches its printed example when local strength is floored at zero and the tax-rebate-adjusted cutoff is used for imperial damage. Applying the printed physical blocking rule and unfloored strength directly changes the reported income gap from approximately −0.80 to −6.09, with the same ordering between the regimes. The conventions that reproduce the published number are inferred from the calculation.

There is a separate issue in the no-threat spending subgame. The stated candidate is a local optimum when both rivals retain territories. Appendix A.1 also allows an expenditure high enough to trigger the other regime’s collapse. Holding capitals fixed at their benchmark locations, this larger deviation raises payoff from 624.48 to 997.93 under the working paper’s rules. The appendix below gives the inequality for when the deviation pays. The audit does not identify global equilibria for the entire game or adjudicate the positive-threat propositions.

## 4.2 Geography affects both speed and persistence

Geographic reach produced a larger and more robust difference than the direction of pressure alone. In the first terrain-weighted sensitivity experiment, under the same severe northern pressure, 20 of 24 Chinese draws and 3 of 24 European draws had unified by year 250. By year 2,000, 13 Chinese and 3 European draws were unified. The potential for eventual unification remained widespread on both maps.

| Severe concentrated pressure | China unified at year 2,000, of 24 | Europe unified at year 2,000, of 24 |
|:--|--:|--:|
| New-seed reference, seven states initially | 12 | 3 |
| Three states initially | 12 | 4 |
| One state initially | 12 | 4 |
| Half the distance penalty | 16 | 11 |
| One and a half times the distance penalty | 9 | 0 |
| Equal median route scale | 9 | 12 |

*Table 1.* The independent seed block varies one assumption relative to the terrain-weighted reference. Source: archived geography stress-test summaries.

Equalizing median route distance reverses the gap under both pressure patterns. Because this intervention also rescales the network over which external pressure travels, it cannot isolate internal reach from exposure attenuation. It does show that the contrast is sensitive to overall geographic scale. The direction effect, by comparison, was mixed. In the reference stress runs, Europe ended unified in 11 of 24 draws under distributed pressure and 3 under concentrated northern pressure. The results support a substantial role for geographic costs in the model and qualify a simple directional-pressure explanation.

![Timing of first unification across geography and pressure settings.](../model/hydraulic/geography-results/geographic-sensitivity.png){width=92%}

## 4.3 Fiscal competition can preserve rivals or generate cascades

When governments retain separate treasuries and can form agreements without merging, greater fiscal capacity can sustain more than one state. Across 384 paired draws under northern pressure, fiscal learning added 54 two-state survivors in Europe and 40 in China relative to the matched alliance-only arms. The gains were concentrated in the middle pressure band. At very high northern pressure, learning rarely closed the fiscal gap.

The same logic changes sign when winners can reinvest revenue from former rivals. Among seven-state starts with coalitions and natural shocks enabled, median first unification shifted from 130 to 96 synthetic years in Europe and from 122 to 111 in China. The stricter indicator of a Qin-like burst requires a buildup of at least 50 years followed by three absorptions in the final 25 years before first unity. This occurred in 35 of 48 European draws and 25 of 48 Chinese draws with all mechanisms on. In this version of the model, both maps unified at least once in all draws. The feedback explains how a contender can pull away. Additional geographic constraints are needed to explain why a similar process should stop at a smaller scale in Europe.

## 4.4 Crisis increases turnover, and cooperation changes the consequences

In the cascade experiments, adding flood and pandemic losses barely changed the median timing of first unification in some settings. It sharply increased the number of later reversals. With seven states initially, coalitions and reinvestment on, mean breakaways rose from about 28 to 55 in Europe and from 20 to 42 in China. Average whole-state absorptions rose in parallel. A shock can therefore open an opportunity for a rival and weaken the arrangement that follows.

Alliance rules change this conclusion. In an earlier crisis experiment, reciprocal savings made alliances nearly permanent, and both initial states survived in all full-arm draws. Removing alliances under northern pressure produced breakaways in 26 of 96 China draws and 7 of 96 Europe draws. Removing epidemics from those same no-alliance scenarios lowered those counts to 14 and zero. These are effects under the selected shock losses and strong renewal incentives. They show why alliance commitment and shock propagation require separate empirical attention. The later multiscale experiment relaxes the use of a single uniform pandemic clock and adds emergency levy and relief responses, but it does not estimate those rules from historical data.

Hydraulic cooperation likewise remained local in the European watershed experiment without a pooled treasury. The largest voluntary agreement network averaged about six of 1,002 catchments before a common harvest shock. Removing the downstream protection benefit produced roughly five fewer voluntary links per draw, while many agreements survived through the transport channel. A pooled treasury expanded networks much further. Pooling is an assigned institution in that comparison, so the result cannot explain how the treasury formed.

## 4.5 Conquest, taxes, and recognition

The overlapping-control experiment separates claims from receipts. Under northern pressure, a future conqueror already received tribute in 200 of 225 European transfers and 237 of 406 Chinese transfers. After accession, a new ruler began with 21% of modeled tax potential in the gradual arms. Among events that achieved sustained direct receipts, the median was 20 years in Europe and 18 in China under northern pressure. The endpoint is reaching at least 60% of available direct taxes for five consecutive years, not simply collecting the first payment. Overlap changed the interpretation of territorial gains much more than the frequency of durable fiscal integration. Gradual collection did the larger share of the work.

A separate experiment added transfer of part of the defeated treasury and short-run loss to production. Captured public cash brought first unification forward in only 3 of 119 matched runs in which both versions unified, with none delayed. Introducing both cash and damage reduced mean unified time in all four geography and pressure cells compared with their baseline. The cash experiment excludes private wealth and does not let the expectation of booty motivate a contest. It distinguishes an immediate balance-sheet transfer from the future return on controlling productive territory.

Recognition primarily lengthened unity. With concentrated pressure on the China map, no bonus yielded 750 unified years on average and strong contingent recognition yielded 1,394. The corresponding Europe figures were 249 and 627. In China under distributed pressure, strong fixed recognition yielded 1,361 years and strong contingent recognition yielded 1,311. Crisis erosion was smaller than the benefit. The recognition stock can therefore distinguish between the persistence of unity and the survival of a particular ruler. It provides limited leverage on the first emergence of unity because it is awarded only after that outcome.

# 5. Discussion

The model gives a coherent account of how several plausible mechanisms can coexist. Terrain and the scale of travel set the reach of government. Fiscal competition can raise the capacity of multiple rivals before reinvestment lets a contender pull away. Networks can cooperate on flood protection without fusing politically. A rapid transfer of territory creates only a claim on future revenue, and crises can reopen competition after consolidation. Recognition can stabilize unity even when a first ruling house fails. These channels address separate historical outcomes, and conflating them can make simulation results look more decisive than they are.

The main negative finding is equally important. A number of settings still produce European unification too readily. A common scale for routes can reverse the regional difference. A concentrated threat can sometimes delay, rather than advance, unification. Strong recognition helps Europe as well as China when assigned symmetrically. These findings are useful because they show which assumptions are carrying a comparison. They leave the historical importance of each mechanism unresolved.

Three empirical tasks follow directly. The first is to align the territory, observation rules, and political units on both maps. The second is to identify comparable hazard records with dates, scales, and recovery windows. The third is to separate ruler survival, dynasty survival, tax integration, and regional versus continent-wide consolidation in the outcomes. Better geographic data would include dated routes and transport modes, rather than treating modern terrain and centroids as a full reconstruction. Tests using wider samples, prospective coding rules, and held-out periods are needed before interpreting the results as estimates of the causes of Chinese or European political development.

# References

- Abramson, Scott F. 2017. “The Economic Origins of the Territorial State.” *International Organization* 71 (1): 97–130.
- Barfield, Thomas J. 1989. *The Perilous Frontier: Nomadic Empires and China*. Blackwell.
- Benedict, Carol. 1996. *Bubonic Plague in Nineteenth-Century China*. Stanford University Press.
- Blöschl, Günter, et al. 2020. “Current European Flood-Rich Period Exceptional Compared with Past 500 Years.” *Nature* 583: 560–66. [DOI](https://doi.org/10.1038/s41586-020-2478-3)
- Chen, Yin, James P. M. Syvitski, Shu Gao, Irina Overeem, and Albert J. Kettner. 2012. “Socio-economic Impacts on Flooding: A 4000-Year History of the Yellow River, China.” *Ambio* 41: 682–98. [DOI](https://doi.org/10.1007/s13280-012-0290-5)
- Elliott, J. H. 1992. “A Europe of Composite Monarchies.” *Past & Present* 137: 48–71. [DOI](https://doi.org/10.1093/past/137.1.48)
- Fick, Stephen E., and Robert J. Hijmans. 2017. “WorldClim 2: New 1-km Spatial Resolution Climate Surfaces for Global Land Areas.” *International Journal of Climatology* 37: 4302–15. [DOI](https://doi.org/10.1002/joc.5086)
- Gao, Jian, X. Hou, Y. Cheng, Y. Ye, Y. Wang, and J. Kong. 2025. “Emergence From the Complex Interactions of Epidemics, Droughts, and Floods: Insights From Ming and Qing Dynasties of China During 1470–1911.” *GeoHealth*. [DOI](https://doi.org/10.1029/2024GH001224)
- Hui, Victoria Tin-bor. 2005. *War and State Formation in Ancient China and Early Modern Europe*. Cambridge University Press. [DOI](https://doi.org/10.1017/CBO9780511614545)
- Kiser, Edgar, and Yong Cai. 2003. “War and Bureaucratization in Qin China: Exploring an Anomalous Case.” *American Sociological Review* 68 (4): 511–39. [DOI](https://doi.org/10.2307/1519737)
- Ko, Chiu Yu, Mark Koyama, and Tuan-Hwee Sng. 2014. “Unified China and Divided Europe.” Center for Economic Institutions Working Paper No. 2014-7, Hitotsubashi University. [Original working paper](https://hit-u.repo.nii.ac.jp/record/2057398/files/wp2014-7.pdf)
- Ko, Chiu Yu, Mark Koyama, and Tuan-Hwee Sng. 2018. “Unified China and Divided Europe.” *International Economic Review* 59 (1): 285–327. [DOI](https://doi.org/10.1111/iere.12270)
- Ko, Chiu Yu, and Tuan-Hwee Sng. 2013. “Regional Dependence and Political Centralization in Imperial China.” Working paper cited in Ko, Koyama, and Sng (2014).
- Lee, Harry F. 2022. “Did Hydro-climatic Extremes, Positive Checks, and Economic Fluctuations Modulate the Epidemics Outbreaks in Late Imperial China?” *Human Ecology*. [DOI](https://doi.org/10.1007/s10745-021-00272-7)
- Lehner, Bernhard, and Günther Grill. 2013. “Global River Hydrography and Network Routing: Baseline Data and New Approaches to Study the World’s Large River Systems.” *Hydrological Processes* 27: 2171–86. [DOI](https://doi.org/10.1002/hyp.9740)
- Lewis, Mark Edward. 2007. *The Early Chinese Empires: Qin and Han*. Harvard University Press. [Publisher](https://www.hup.harvard.edu/books/9780674057340)
- Liu, Q., C. Qin, S. Zhang, and J. Liu. 2025. “Trends of Infectious Diseases, Epidemic Patterns, and the Association with Meteorological Events: 2500 Years of Evidence from an Observational Study.” *Journal of Global Health* 15: 04254. [DOI](https://doi.org/10.7189/jogh.15.04254)
- Menefee, Trey. n.d. *Coast or Herds? Out-of-Africa Dispersal Model*. Software repository. [Code and documentation](https://github.com/TreyModels/ooa-coast-vs-herds)
- Mouritsen, Henrik. 1998. *Italian Unification: A Study in Ancient and Modern Historiography*. Institute of Classical Studies, University of London.
- Natural Earth. n.d. “1:110m Land.” [Dataset](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/)
- Nüssli, Christos. 2011. *Euratlas*. Historical maps cited in Ko, Koyama, and Sng (2014). [Source site](https://www.euratlas.com/about.html)
- Ostrom, Elinor. 1990. *Governing the Commons: The Evolution of Institutions for Collective Action*. Cambridge University Press. [DOI](https://doi.org/10.1017/CBO9780511807763)
- Pines, Yuri. 2009. *Envisioning Eternal Empire: Chinese Political Thought of the Warring States Era*. University of Hawai‘i Press. [Publisher](https://uhpress.hawaii.edu/title/envisioning-eternal-empire-chinese-political-thought-of-the-warring-states-era/)
- Pines, Yuri. 2012. *The Everlasting Empire: The Political Culture of Ancient China and Its Imperial Legacy*. Princeton University Press. [Publisher](https://press.princeton.edu/books/hardcover/9780691134956/the-everlasting-empire)
- Rossabi, Morris. 1988. *Khubilai Khan: His Life and Times*. University of California Press. [Publisher](https://www.ucpress.edu/books/khubilai-khan/paper)
- Schmid, Boris V., Ulf Büntgen, W. Ryan Easterday, Christian Ginzler, Lars Walløe, Barbara Bramanti, and Nils Chr. Stenseth. 2015. “Climate-driven Introduction of the Black Death and Successive Plague Reintroductions into Europe.” *PNAS* 112: 3020–25. [DOI](https://doi.org/10.1073/pnas.1412887112)
- Scott, James C. 2009. *The Art of Not Being Governed: An Anarchist History of Upland Southeast Asia*. Yale University Press. [Publisher](https://yalebooks.yale.edu/book/9780300169171/the-art-of-not-being-governed/)
- Spyrou, Maria A., et al. 2022. “The Source of the Black Death in Fourteenth-Century Central Eurasia.” *Nature* 606: 718–24. [DOI](https://doi.org/10.1038/s41586-022-04800-3)
- Tilly, Charles. 1985. “War Making and State Making as Organized Crime.” In *Bringing the State Back In*, edited by Peter B. Evans, Dietrich Rueschemeyer, and Theda Skocpol, 169–91. Cambridge University Press. [DOI](https://doi.org/10.1017/CBO9780511628283.008)
- Tilly, Charles. 1990. *Coercion, Capital, and European States, AD 990–1990*. Basil Blackwell. Expanded edition published in 1992 as *AD 990–1992*.
- von Glahn, Richard. 2016. *The Economic History of China: From Antiquity to the Nineteenth Century*. Cambridge University Press.
- Wakeman, Frederic Jr. 1985. *The Great Enterprise: The Manchu Reconstruction of Imperial Order in Seventeenth-Century China*. University of California Press. [Publisher](https://www.ucpress.edu/books/the-great-enterprise/paper)
- Wilkinson, Endymion. 2012. *Chinese History: A New Manual*. Harvard University Asia Center.
- Wittfogel, Karl A. 1957. *Oriental Despotism: A Comparative Study of Total Power*. Yale University Press.
- Wolters, O. W. 1999. *History, Culture, and Region in Southeast Asian Perspectives*. Revised edition. Cornell Southeast Asia Program Publications.
- Wright, Arthur F. 1978. *The Sui Dynasty: The Unification of China, A.D. 581–617*. Alfred A. Knopf.
- Yu, Shiyong, W. Li, L. Zhou, X. Yu, Q. Zhang, and Z. Shen. 2023. “Human Disturbances Dominated the Unprecedentedly High Frequency of Yellow River Flood over the Last Millennium.” *Science Advances* 9: eadf8576. [DOI](https://doi.org/10.1126/sciadv.adf8576)

# Appendix A. Replication and formal specification

## A.1 The working-paper benchmark

On the unit interval let $t$ be distance from a capital and let $M$, $\beta$, and $\theta$ denote ruler investment, the quadratic distance penalty, and the coefficient of investment cost. Local strength is $M-\beta t^2$. A one-sided external threat of intensity $\Lambda$ diminishes by $\alpha$ per unit distance. With minimum protected share $\delta$, the one-sided imperial investment is $\max[0,\Lambda-\alpha(1-\delta)]$ in the relevant no-rebate case. The Appendix A.6 example also admits a rebate. The numerical integration in `reproduce_paper.py` explicitly evaluates the first zero of the residual-damage polynomial and a second convention that floors local strength and uses the rebate-adjusted cutoff. Publication references distinguish the 2014 working-paper equations from the 2018 article.

Holding two distinct capitals fixed at separation $d$, the interior symmetric candidate is $M=y/(4\beta\theta d)$, with taxable income $y$ and payoff $y/2-\theta M^2$. At the candidate capital separation, $d^3=y/(4\theta\beta^2)$ and $M=\beta d^2$. Under the collapse rule, spending just above $M+\beta d^2$ secures the whole tax base. The payoff gain from doing so approaches
$$
y/2-\theta\big[(2M)^2-M^2\big]=y(1/2-3d/4).
$$
Thus a strict profitable deviation exists at that candidate for $d<2/3$. The test concerns the no-threat spending subgame conditional on the stated capitals. It does not establish an alternative equilibrium or a positive-threat result. See [the audit](../model/audit_equilibrium.py) and [replication notes](../model/REPLICATION.md).

## A.2 Geography and defense

Denote geographic units by $i$, seats by $c$, and modeled population weights by $w_i$. Paths have lengths $d_{ci}$, scaled by 1,500 equivalent kilometers in the spatial solver. Terrain routes add penalties for relief and endpoint elevation changes and a discount on low-gradient downstream connections. These are approximations to reach. If $e$ indexes active frontier directions and $d_{ie}$ is the closest route to an entry catchment, define
$$
u_{ie}=\exp(-d_{ie}/1050), \qquad
x_i=\lambda\sum_e q_e\frac{u_{ie}}{\sum_j w_j u_{je}},
$$
where $q_e$ are pressure shares and $\lambda$ is the common population-weighted scale, conditional on the draw. Each candidate ruler in state $S$ chooses the smallest $m$ that covers the population threshold, then selects the cheapest capital:
$$
M_S=\min_{c\in S}\inf\left\{m:\sum_{i\in S} w_i
\mathbf{1}\{m\ge x_i+\beta d_{ci}^2\}\ge
\delta\sum_{i\in S}w_i\right\},\qquad D_S=\theta M_S^2.
$$
The code uses a weighted order statistic, a tie-break based on within-state travel distance, and a baseline $\delta=.60$, $\theta=.42$. For a polity’s political capacity at a district the geography arm also uses an attenuation factor $\exp(-\kappa d_{ci}^2)$. The simulation retains the pressure and protection mechanism while dropping the original one-dimensional blocking and two-stage solution. The equal-scale stress arm rescales both exposure travel and within-state distances. See [geographic implementation](../model/hydraulic/cascade_geography.py) and [stress test](../model/hydraulic/geography_stress.py).

## A.3 Resources, hydraulic agreements, and political capacity

The catchment farm proxy averages cell-specific temperature and rainfall factors multiplied by an elevation discount and discounts relief across the catchment. The temperature factor is $\operatorname{clip}((T+1)/11,.08,1)$, rainfall is $\operatorname{clip}((P-210)/480,.08,1)$, elevation is $\exp[-\max(z-300,0)/1800]$, and relief enters as $\exp[-(z_{.9}-z_{.1})/3600]$. Coastlines, flow and modern climate are observable inputs; the economic transformations are assumptions. [Data preparation](../model/hydraulic/prepare.py)

In the hydraulic experiment, local communities finance works subject to a dues ceiling. A link with cost $K$ can form in the federated arm only if
$$
\min(B_i,V_i)+\min(B_j,V_j)\ge K,
$$
where $B$ is available funding and $V$ is the participant’s benefit. Trade benefits accrue at both endpoints, while flood protection accrues at the downstream end. Renewing an existing agreement costs less than forming a new one. The pooled arm funds projects under the aggregate revenue cap, ranked by surplus. Removing the downstream spillover preserves transport benefits. Shuffling the farm index preserves aggregate productive resources after scaling. These interventions separate voluntary governance from assigned fiscal pooling, in the spirit of Ostrom, and distinguish network cooperation from the strong hydraulic-state proposition. [Hydraulic experiment](../model/hydraulic/experiment.py)

In the cascade model, $Y_i=\bar Y_i H_iL_i(1-F_i)$ combines base output, a harvest multiplier, labor persistence, and flood loss. District receipts before recognition adjustments are $0.32Y_i A_i$, where $A_i$ is collection authority. Administrative and frontier costs are charged before reinvestment. If $R_s$ is revenue, $U_s$ is upkeep, and $E_s$ is revenue eligible for reinvestment, the capacity stock follows
$$
I_s=\min(0.26E_s,0.45[R_s-U_s]_+),\qquad
K_{s,t+1}=0.88K_{s,t}+I_s.
$$
Removing reinvestment from new territory restricts $E_s$ to established districts while leaving their new peers’ taxes available for general expenses. Treasury balances pay investment, finance relief in the institutions arm, and accrue borrowing costs. After the floor $-0.21\bar Y_s$ is reached, unmet obligations feed fiscal stress with persistence 0.84. Abstract effective capacity uses current production, $K$, and positive cash, discounted by fiscal stress. Rival support is conditional on geography and exposure to the leading polity. The model permits a local transfer, whole-polity absorption, or breakup. It records the first unification and applies the scripted succession disturbance after 12 years to surviving first unified polities, with a 40-year assessment window. [Cascade implementation](../model/hydraulic/cascade_experiment.py)

## A.4 Territorial receipts, shocks, and legitimacy

The overlapping-control experiment allocates each district’s taxable ceiling $T_i$ across direct receipts, indirect claims, and income kept locally:
$$
T_i=A_iT_i+B_iT_i+(1-A_i-B_i)T_i,
\qquad A_i,B_i\ge0,\quad A_i+B_i\le1.
$$
A new ruler’s direct share is $0.21$ in gradual arms. Its authority rises with support and erodes with reach, fiscal strain, and damage. A former ruler or eligible adjacent patron can receive some of the remaining amount in the overlap arm. Integration means at least five consecutive years of at least 60% direct collections. We classify reversals and integrations in fully observed 50-year windows, including reversals after integration. Accession cohorts differ across treatments because the model changes which conquests occur. [Control experiment](../model/hydraulic/control_experiment.py)

The legitimacy experiment groups hazards at local, regional, and broader scales. A temporary labor loss is followed by mean reversion. Clustered flood losses affect production and can trigger a claim for relief. For state $s$, write $P_s$ for potential receipts, $C_s$ for opening cash, and $D_s$ for modeled disaster exposure in units of potential receipts. Relief is
$$
R^{\rm relief}_s=\min(1.25D_s,\;0.32[C_s]_++0.08P_s).
$$
Normalized unmet relief $u_s$ adds to a persistent grievance $g_s$. A levy $\ell_s$ raises current revenues and adds later grievance. The receipts multiplier is the clipped value of $1+\ell_s+\eta L_s-.23\min(g_s,1)$, where $L_s$ is recognition and $\eta\in\{0,.10,.24\}$. Grievance evolves as $0.84g_s+1.8u_s+.34m_s+.13\ell_s$, with $m_s$ denoting unmet fiscal obligations. A first unified polity receives recognition of 0.80 before ordinary recovery toward one. Recognition falls outside unity and, in contingent arms, erodes additionally with repeated unaddressed need, fiscal strain, defeat, and succession. It also enters remittance, rebellion, and claimant comparisons. This is a test of contingent recognition rather than an operationalization of historical beliefs from primary records. [Legitimacy implementation](../model/hydraulic/legitimacy_experiment.py)

The spoils arm transfers $0.65$ of positive conquered public cash times the income share of the transferred districts. Cash is conserved at the transfer step. The damage arm applies an initial output discount of $0.20$, capped at $0.45$ with overlapping episodes, and the impairment retains $0.82$ of its remaining value per year. Both interventions are synthetic. The cash transfer reaches the treasury rather than the recurring tax stream. [Spoils implementation](../model/hydraulic/spoils_experiment.py)

# Appendix B. Literature-to-code map and replication protocol

| Historical or theoretical claim | Operation in the package | Boundary of inference |
|:--|:--|:--|
| Ko, Koyama, and Sng (2014, 2018), frontier pressure and local protection | `reproduce_paper.py`, `audit_equilibrium.py`, `SpatialDefense.defense` | Appendix A.6 replication is convention-dependent. The spatial solver does not solve their full analytical game. |
| Tilly (1985, 1990), extraction, protection, and making states | `alliance_experiment.run`, `cascade_experiment.simulate`, `Institutions.revenue` | Trained capacity, levy, and relief rules represent selected channels. No historical tax series is fitted. |
| Hui (2005), balancing and the accumulation of advantage | Conditional coalition support and investment of acquired revenue in `cascade_experiment.py` | Coalition costs and defection are schematic. Capture opportunities are not a diplomatic reconstruction. |
| Kiser and Cai (2003), Lewis (2007), Qin administration and mobilization | Reinvestment stock, transfers, and delayed tax integration | Qin is a benchmark pattern of buildup and rapid absorption, not a historically initialized actor. |
| Barfield (1989), steppe political dynamics | Geographic threat scenarios and alternative pressure distributions | Frontier powers are not endogenous organizations in the released runs. |
| Wittfogel (1957), Ostrom (1990), administrative scale and local cooperation | `hydraulic/experiment.py`, local, federated, and pooled financing | Agreement networks are not states. Pooled fiscal authority is assigned. |
| Scott (2009), Wolters (1999), differentiated political reach | `control_experiment.py`, direct receipts, predecessor claims and local residual | One additional claimant at most. Many informal institutions remain unobserved. |
| Chen et al. (2012), Blöschl et al. (2020), Yu et al. (2023), flood heterogeneity | `prepare.py`, regional hazard and clustered event inputs | Modern climate and archival studies motivate scenario structure. Rates are synthetic. |
| Benedict (1996), Schmid et al. (2015), Lee (2022), Liu et al. (2025), Gao et al. (2025), disease timing and compound hazards | `crisis_draws`, local, regional and broad loss pulses | Historical records differ in scope and coverage. There is no pathogen or spread model. |
| Pines (2009, 2012), unity and legitimate rule | `Institutions`, recognition, fiscal remittances and succession | Recognition is granted after first unity. The experiment cannot explain first unification through recognition. |
| Menefee, *Coast or Herds?*, paired geography workflow | Common seeds and stored counterfactual results | Shared draws improve internal comparisons, independently of external historical validity. |

See the [runbook](../README.md) for commands, the [machine-readable archive index](archive-index.csv) for output group and run counts, and the [full source appendix](source-appendix.md) for all Python, C, JavaScript, and browser-interface source. The executable copies remain in [the model directory](../model/).
