# Show the demo without on-screen fictional labels

The GM presentation should read as the product, not as a mock-up, so the screens no
longer mark themselves as fictional or as a demonstration. The user decided this
while preparing for the presentation. It narrowly supersedes ADR 0001 on labelling.
The Partner Sales catalogue drops "Fictional" from its product descriptions, the
login page drops its demonstration notice, and the Partner Sales disclaimers and
headers no longer call the simulation fictional. Outside Partner Sales, Financial
Health drops its synthetic-statements notice and its printed report line, the
financial assistant drops "synthetic demonstration" from its subtitle, and the
payment badges read "Synthetic payments" instead of "Demo · Synthetic payments".

Only the labels change. The data is still fictional sample data, and every boundary
in ADR 0001 and ADR 0002 stands: simulation records stay in server memory, separate
from every financial evidence source, change no production table, and are not
actual orders, invoices or obligations. The screens still say the simulation is
separate from recorded evidence, the header still shows the sample-data badge, and
payment badges still name the payment source. The presenter states that the data is
sample data, and `docs/GM_DEMO.md` keeps saying so to its readers. Code comments
keep the word "fictional", because they describe the code to its maintainers.

The cost is that a screenshot or screen share shown out of context no longer says
the figures are invented. Before anyone outside the presentation audience uses the
demo, such as a Finance pilot, revisit this decision.
