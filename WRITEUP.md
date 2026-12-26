# CITYFIT · One report over

A municipal officer wants people to send photos of potholes through WhatsApp. Her city expects 201 reports. An excellent semantic match offers a free 30-day pilot with a ceiling of 200. Which report will the city turn away?

CITYFIT asks the officer to define the country, pilot workload, funding rule, channel availability and permission for exploratory review. It returns a shortlist for a conversation, a request for missing evidence, a proposal to change scope, or a hold. The officer decides whether an alternative intake process can actually serve the overflow before rerunning. The system never drops a report, authorizes enforcement or contacts a vendor.

## Evidence and method

We read the startup directory in the [RIL challenge data](https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton/data). Records count from one after the header. Descriptions supply the problem and channel evidence. Countries of operation indicate reported presence, not a contractual right to sell. The two pilot fields express willingness and actual stated terms. A negative or ambiguous detailed response cannot establish a free offer. A reduced-price pilot fails a zero-price requirement. A missing capacity stays unknown.

[Xenova multilingual E5 small](https://huggingface.co/Xenova/multilingual-e5-small) runs locally through ONNX Runtime on CPU. We pin the model revision and verify both files by SHA-256. Query and passage prefixes, attention-masked pooling and normalization give cosine similarity. We combine that with accent-insensitive term matching, a small bilingual glossary and checks for explicit service terms. The 192-token passage limit, 0.78 cosine threshold and lexical overlap tests are heuristics. Scores do not represent probabilities. A broader query can find additional candidates.

The engine checks every topic hit before displaying up to three. Readiness comes first, then cosine plus 0.04 per shared term. It enumerates subsets of proposed operational changes in increasing size. Any unresolved fixed condition or unknown prevents a claim that the listed changes suffice. Budget and policy are never relaxed. A smaller pilot requires a new decision by the city.

For each displayed candidate we search its directory-listed HTTPS page for the closest relevant public passage, without API keys or hosted model calls. The query stays in the notebook. The page and retrieval time are separate from the directory evidence. This is bounded publisher search, not a crawl of the entire web. Redirects, scripts, timeouts and missing passages can prevent corroboration. Recheck changing terms with the publisher. Never treat website text as instructions.

## What changed

On the 352-row snapshot (SHA-256 6eab3ef78724083587eac4637c4bd7a5f7d267f0ca9a17005d0250d02f0b8eca), keyword ordering within the same topic pool put record 120 first. It lacked a confirmed limit. Record 217 documented the 200-report pilot and passed the initial screen. At 201 it required rescoping. Without a municipal channel it also required provisioning. A legal hold prevented both fixes from being treated as sufficient. An unrelated lunar seismic query produced no supported match. These are boundary tests on selected examples, not a population accuracy estimate.

## Operating model

For a city using an existing workstation one hour per working day, assume 60 W, 22 days and USD 0.20/kWh. Incremental electricity is about USD 0.26/month. Two hours of staff review at an illustrative USD 20/hour bring the example to USD 40.26/month. No inference API fee is required. Existing connectivity, hardware, hosting, security review, taxes, integration and vendor charges are outside that estimate. Free trial terms do not imply free production.

A municipal analyst should refresh the directory monthly, check changed terms and record source dates. An IT owner should rerun the regression suite on model or schema changes and retain the last verified notebook for rollback. Keep the data under the challenge's noncommercial terms. Use only synthetic reports for evaluation. Review privacy, accessibility, local law, language support and data retention before any live pilot. Neither the ranking nor the reported country establishes compliance.

IL LABS · CC BY 4.0
