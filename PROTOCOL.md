# Physical mechanism trials

The question is whether instructions made from raw demonstrations help adults operate unfamiliar products on the first attempt. The target is 10,000 randomized attempts on 100 independently chosen mechanisms across 10 outside operators, with a second evaluator reproducing the result on a fresh cohort. SLIME goal: teach-the-mechanism

## Open the first held-out case

Before either maker sees the case, the outside evaluator reviews the [candidate inventory and draw](selection/README.md). The host prepares the selected reversible, low-risk task on a product they already have. Keep the product identity, mechanism and any manuals out of the production crews' hands until the input is released. Record the selection before showing either crew how it works. Keep the product revision, reset position, neutral outcome prompt, 90-second limit, correct endpoint, wrong moves and stop conditions in the host's record. Prefer one exact, observable endpoint such as “the wheel is seated and spins freely.” Verify the item can be reset to the same start state every time. Keep spare parts and hazardous actions out of the task.

Film one uninterrupted learner-view run and one side view, each from the reset state. Show the initial state, hand contact, movement and final state. Aiming for the same start view as the learner reduces a known source of instruction error. Keep narration, manual pages and explanatory captions out of the footage. The same source bytes, task prompt, output limits, tools budget and deadline go to both makers. Record the model and version, editing tools and actual budget used. The manufacturer arm gets the best official material available for the exact task. Freeze and hash all three materials, the scoring rule and the analysis plan before enrolling learners.

### First case handoff

Use the [copyable host case sheet](host-case.md) to record the choice privately and give both makers matching production inputs.

The host can return an anonymous case code and contact route while the item is still held out. The host's private case record should contain the following evidence before release.

| Record | What to keep |
| --- | --- |
| Selection | Who chose the item and when, exact make and revision, why the task is reversible, and whether either maker previously saw it |
| Task | Neutral prompt, starting-state photo, reset check, allowed objects, 90-second limit, and stop conditions |
| Score | One observable endpoint, what counts as outside assistance, what defines the end of the first attempt, and examples of wrong moves |
| Official instructions | Exact revision match, source URL and retrieval time, available official alternatives, and the one selected artifact with its SHA-256. Record why it best covers the target task. A case without a usable official comparator cannot enter the three-arm series. |
| Production inputs | Both original clips with SHA-256 digests, the neutral prompt, shared output limits and tools budget, one deadline, and the send and receipt times for both arms |

Keep the official instructions and host score out of the production bundle. The host sends both makers the same bundle in one handoff and checks that both received the same digests. Both makers should submit independently. Before recruiting, the evaluator records hashes of the three exact participant-facing materials and the scoring rules alongside the assignment and analysis plan. Record which maker actually ran in the independent multimodal arm. The public Assembly101 case below was already visible to the production side.

## Run and score

The [one-site field procedure](field/README.md) implements a concealed
random order within a site and mechanism, a separate scorer sheet, and
a witnessed score lock. Use a fresh allocation for each site and case.
Rehearse the custody handoff before enrolling anyone.

Enroll adults who opt in and have never performed the task on this product. Assign each learner to one arm using a concealed random sequence blocked by site and mechanism, with the three arms equally allocated. Give each learner a single assigned instruction and the same neutral prompt, starting state and access to the assigned material. The facilitator resets the object and gives no coaching. Start the task clock when the learner may first touch the object. Stop at success, abandonment, the time limit, or the predefined stop condition.

Record a random participant ID, site and case codes, start state confirmed, first move code, endpoint code, seconds, wrong move count, and any reason for abandonment or interruption. Maintain the allocation key apart from the outcome sheet. Ideally, a scorer observes only the attempt or a consented, hands-only recording with treatment material out of frame. Keep the anonymized result and record exclusions and missing data before revealing assignments.

The primary outcome is completing the requested physical change within the limit, unaided, on the initial attempt under the case's success rule. Count abandonment and task timeouts as failures. Assess wrong moves and time separately. For the public claim, freeze how site and mechanism clusters are handled, compare absolute success differences against both arms with simultaneous confidence intervals, and report the full distribution by mechanism. Require at least a 15-point pooled gain against each comparator and intervals excluding zero. Publish the outcome rules, provenance, all arms, anonymized rows and failures. Give an independent evaluator the protocol, production workflow and fresh cases for replication without real-time coaching from us.

### First-attempt evidence

Before assignment, specify which actions end the attempt and which adjustments
remain part of it. Keep ordinary inspection available. For a live first-move
rating, save the decision and timestamp before viewing a subsequent retry.
Score eventual recovery separately if the first attempt already ended.
Keep the entire recording for endpoint review with consent. Both makers
still receive complete demonstrations. The [timing control](timing/README.md)
illustrates why a later action can change retrospective judgments.

## Intake

Outside operators can send trendlane a host nomination or an offer to hold an eligible object. Keep object identity and mechanics in the host's possession until we have the two production inputs ready to release simultaneously. Current physical trials, confirmed hosts, and independent results are all zero.

### Lending libraries as trial sites

Start with an operator that lends the same item to successive first-time borrowers and already maintains the original manual. Offer to answer one question from its checkout desk. Can first-time borrowers complete a step that currently prompts staff to intervene? The operator chooses the low-risk, reversible step, films two hands-only views on a phone and keeps the model and manual private until intake. SLIME makes one set of instructions. The evaluator holds the concealed assignments and oversees a report the operator can act on. Staff can offer an optional short session at pickup once the materials are frozen. Borrowing and ordinary staff help continue as usual afterward, including for people who decline. Keep the trial score out of the borrowing record.

Share Shed is the first route to pursue. It already sends borrowers exact manuals and points them to manufacturer videos when available. It can supply a real official comparator without asking volunteers to hunt for it. Leamington is a separate operator whose volunteers already welcome visitors and check and maintain items. London Library of Things has a public route for local partnerships. These are candidate operators. Each would choose its own case; branches managed by one organization do not by themselves establish ten independent operators. [Share Shed operations toolkit](https://www.shareshed.org.uk/wp-content/uploads/2024/12/Setting-Up-and-Sustaining-a-Library-of-Things-FINAL-2.pdf#page=35) · [Leamington volunteer roles](https://leamingtonlibraryofthings.co.uk/get-involved/) · [London local partnerships](https://www.new-content.libraryofthings.co.uk/contact)

[Assembly101 procedural benchmark](https://assembly-101.github.io/) · [Visual Context Misalignment in Instructional Videos for Physical Tasks](https://arxiv.org/abs/2605.17184) · [Identification and Validation of Cognitive Design Principles for Automated Generation of Assembly Instructions](https://www.tc.columbia.edu/faculty/bt2158/faculty-profile/files/esforautomatedgenerationofassemblyinstructions.pdf)

## Public reference case

[Red take-apart car wheel](car-wheel.md) is the first visual instruction card extracted from footage of a real object. The three crops show the start, the location of hand contact and the separate pieces at the end. The case uses a public example for development. It is ineligible for the held-out series.
