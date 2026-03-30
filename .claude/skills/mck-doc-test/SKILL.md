
# Skill: Test and Review MongoDB Controllers for Kubernetes Documentation

This Claude Code skill takes a **specific MongoDB Controllers for Kubernetes (MCK) documentation URL** (latest / current version only), reproduces the documented steps **locally** against your existing cluster, and generates a **summary report** of issues and suggested improvements.

It is tailored to your local environment:

- **Cluster**: `k3d-mongodb-mck-cluster`
- **Namespace**: `mongodb-operator`
- **Docs root**: [`https://www.mongodb.com/docs/kubernetes/current/`](https://www.mongodb.com/docs/kubernetes/current/)
- **Local helper repo**: [`https://github.com/vinilage/mck-om`](https://github.com/vinilage/mck-om)
- **Reports folder**: `./mck-doc-test`
- **Report file name**: `MCK-test-YYYY-MM-DD.md` (using today’s date)

---

## Usage

1. **Provide input to the skill**:

   - **Required**: the exact **URL** of the MCK doc page under the *current* version you want to test, for example:  
     - `https://www.mongodb.com/docs/kubernetes/current/quick-start/`  
     - `https://www.mongodb.com/docs/kubernetes/current/install/`  
     - `https://www.mongodb.com/docs/kubernetes/current/deploy-ops-manager/`

2. The skill will:

   - Verify basic environment assumptions.
   - Parse the documentation page and identify the **main procedural flow** (commands, manifests, and prerequisites).
   - Execute the **relevant steps locally** as close as possible to how a customer would.
   - Handle **waits for pods/resources** to become ready.
   - Log **what works, what doesn’t, and what is unclear**.
   - Produce a **summary report** at `./mck-doc-test/MCK-test-&lt;today&gt;.md`.

3. Review the generated report and use it as input for **doc updates / tickets / PRs**.

---

## Assumptions & Permissions

- The **k3d cluster is already created and running**.
- The skill may **execute any shell command** on your laptop, including but not limited to:
  - `kubectl`, `k3d`, `helm`, `docker`, `curl`, `jq`, `sed`, `awk`, `bash` scripts, etc.
- The skill may **create, modify and delete Kubernetes resources** in your cluster, particularly in the `mongodb-operator` namespace.
- The skill may **read and modify files** under the `mck-om` folder (e.g., to align manifests with the docs or create helper files), but:
  - It will **not commit or push** anything.
  - All modifications are assumed to be **local and disposable**.
- Any credentials / licenses / secrets that are **not explicitly part of the documentation steps** are assumed to be **already present** and configured in your environment.

---

## High-Level Flow

1. **Input & Validation**
2. **Environment Check**
3. **Documentation Fetch & Parse**
4. **Test Plan Derivation**
5. **Execution & Observation**
6. **Issue Detection & Classification**
7. **Report Generation** (`MCK-test-YYYY-MM-DD.md`)
8. **Cleanup (best effort, optional depending on doc)**

Each is described in more detail below.

---

## 1. Input & Validation

**Inputs**

- `doc_url` (string, required):  
  The exact MCK documentation URL to test, under the **current** version, e.g.:  
  `https://www.mongodb.com/docs/kubernetes/current/install/`

**Validation Rules**

1. **Belongs to MCK current docs**:
   - Must start with:  
     `https://www.mongodb.com/docs/kubernetes/current/`
2. **Not a non-procedural aggregation page**:
   - If the page is a pure overview with no actionable steps (no commands, no manifest references), the skill:
     - Records this in the report as **"Non-procedural page"**.
     - Suggests linking to more concrete procedural sections.
     - Exits without running cluster-changing actions.

If validation fails, the skill exits with a short explanation and does **not** touch the environment.

---

## 2. Environment Check

The skill runs a quick sanity check against your local setup:

- **Kube context**:
  - `kubectl config current-context` **must** be `k3d-mongodb-mck-cluster`.
- **Namespace presence**:
  - `kubectl get ns mongodb-operator`
- **Cluster reachability**:
  - `kubectl get nodes`
- **CLI tools**:
  - `kubectl`, `helm`, `docker` present in `$PATH`.
- **Working directory**:
  - Repository **`mck-om`** is present and readable (either current dir or a configured path).
- **Reports folder**:
  - Ensures `./mck-doc-test` exists (creates it if missing).

Any failure here is logged as a **critical precondition failure** in the report, and the test stops.

---

## 3. Documentation Fetch & Parse

1. **Fetch HTML / content** of `doc_url`.
2. **Extract main procedural content**:
   - Code blocks marked as:
     - Shell commands (`bash`, `sh`, no language tag but shell-style).
     - Kubernetes manifests (`yaml`, `yml`).
   - Explicit preconditions and notes (`Prerequisites`, `Before you begin`, `Important`, etc.).
3. **Normalize commands**:
   - Capture each command block as a **step** with:
     - Raw text
     - Type: `shell` or `kubectl` or `helm` or `yaml-apply`
     - Dependence on prior steps (e.g., manifest created earlier)

4. **Ignore or annotate clearly non-local bits**:
   - Any steps that assume **cloud resources** not available locally (e.g., external load balancers) are still recorded, but tagged as **“partially simulated”** if exact behaviour cannot be reproduced in your local K3d cluster.

---

## 4. Test Plan Derivation

From the parsed documentation, the skill builds a **test plan**:

- **Pre-steps** (from docs prerequisites) that can be verified locally:
  - Example: “Ensure `kubectl` is installed” (validated, not re-installed).
  - “Ensure a Kubernetes cluster is running” (already checked in Step 2).
- **Core scenario steps**:
  - Sequential commands / manifest applications that represent the main doc flow, for example:
    - Installing the operator via Helm.
    - Applying CRDs or custom resources.
    - Deploying Ops Manager, replica sets, Search, etc.
- **Verification steps**:
  - `kubectl get ...` checks.
  - Pod **readiness / status** checks.
  - Commands that confirm a resource is reachable or configured correctly.

**Classification**

Each planned step is labeled as:

- `required`: critical to the main flow.
- `optional`: supplementary / alternative (e.g., “Option A: Helm, Option B: kubectl apply”).
- `verification`: post-condition checks.

The skill will **prefer and follow exactly one main path** when multiple alternatives are present, typically the primary recommended procedure on the page.

---

## 5. Execution & Observation

### 5.1 Step Execution

For each step in the plan, the skill:

- Executes **exactly the command from the docs** by default.
- If the command clearly conflicts with your fixed environment (e.g., different namespace / context), it:
  - Tries a minimal, documented-consistent adjustment (e.g., add `-n mongodb-operator` if the doc shows namespace usage explicitly elsewhere).
  - Logs any deviation from the literal docs as a **documentation clarity or correctness point**.

### 5.2 Waiting for Resources

For steps that imply or state “wait for the pods to be ready” or similarly:

- The skill actively **waits** and polls Kubernetes, for example:
  - `kubectl wait --for=condition=Available deployment/<name> -n mongodb-operator --timeout=&lt;reasonable&gt;`
  - `kubectl get pods -n mongodb-operator -w` (polling logic)
- If resources do not reach a **Ready/Succeeded** state within a reasonable timeout (configurable), the step is marked as:

  - **Critical failure** if the rest of the flow depends on it.
  - Adds a note if the doc does not **clearly communicate expected wait times or readiness checks**, suggesting adding them.

### 5.3 Error Handling & Continuation Policy

- On **non-critical step failure**:
  - The skill logs the failure and attempts to continue with subsequent steps **that do not strictly depend** on the failed one.
- On **critical step failure** (e.g., operator installation fails, Ops Manager never becomes ready):
  - The skill:
    - Attempts any immediate light diagnostics (events, logs summary).
    - Marks the failure as **Critical**.
    - Stops executing further dependent steps.
    - Clearly records in the report where and why it stopped.
- It never silently skips a documented step:
  - If a step is intentionally skipped due to environment constraints, that is **explicitly logged** as a doc–vs–local discrepancy.

---

## 6. Issue Detection & Classification

Each deviation or problem encountered is classified for the report:

### 6.1 Categories

- **Critical Breakage**
  - A documented step **fails in a straightforward, default environment** (your K3d cluster) following the docs exactly or with only environment-alignment tweaks.
  - Examples:
    - Commands with incorrect flags/options.
    - Manifest that cannot be applied due to validation errors.
    - Services / deployments never become ready with no clue or missing required doc steps.
- **High-Severity / Usability**
  - Docs omit **important prerequisites** or assumptions, causing likely failure/confusion.
  - Example: Required namespace, CRDs, image pull secret, or minimum resource requirements not clearly stated.
- **Clarity / Completeness Issues**
  - Ambiguous wording or missing details that would confuse customers, though the flow might still work.
  - Example: Vague references like “set up the operator as usual” without linking to a concrete section.
- **Consistency / Version Mismatch**
  - References to **deprecated resources** or old names that don’t match the current operator (MCK) or CRDs.
  - Example: Mentioning “MongoDB Enterprise Kubernetes Operator” without clarifying it’s replaced by MCK or linking to migration notes.

### 6.2 Data Captured per Issue

For each identified issue, the skill records:

- **Issue ID** (local incremental).
- **Type/Severity** (`Critical`, `High`, `Clarity`, `Consistency`, etc.).
- **Doc context**:
  - The **URL** and, if possible, **heading / section name**.
- **Relevant snippet** from the docs (quote or paraphrase).
- **Observed behaviour** in your environment.
- **Expected behaviour** according to the docs.
- **Suggested doc change**:
  - Concrete recommendation (e.g., add a note, update a command, clarify pre-reqs, link to related section, add a warning).

---

## 7. Report Generation

At the end of the run (or on critical early stop), the skill creates:

- Path: `./mck-doc-test/MCK-test-&lt;YYYY-MM-DD&gt;.md`

### 7.1 Report Structure

An example outline:

```markdown
# MongoDB Controllers for Kubernetes Doc Test Report
**Date:** 2026-03-30  
**Doc URL:** https://www.mongodb.com/docs/kubernetes/current/...

## 1. Summary

- **Overall outcome:** (e.g., Partial success, critical failure at step X)
- **Critical issues found:** N
- **High-severity usability issues:** M
- **Clarity / consistency suggestions:** K

## 2. Environment

- **Kubernetes context:** k3d-mongodb-mck-cluster
- **Namespace used:** mongodb-operator
- **Local helper repo:** mck-om (path: ./mck-om)
- **Docs version:** current (v1.7.0 at time of test)
- **Date of test:** 2026-03-30

## 3. What Was Tested

- **Doc page:** &lt;Title if available&gt;
- **URL:** &lt;doc_url&gt;
- **Main flow covered:**
  - Step 1 - &lt;short description from docs&gt;
  - Step 2 - ...
  - ...

## 4. Critical Problems (Blocking)

1. **[Critical] &lt;Short issue title&gt;**
   - **Section:** `&lt;section heading&gt;` (if detectable)
   - **Doc snippet:** `&lt;quoted or summarized&gt;`
   - **Observed behaviour:** &lt;what happened when running the step&gt;
   - **Expected behaviour:** &lt;what the docs lead users to expect&gt;
   - **Impact:** &lt;why this blocks customers&gt;
   - **Suggested doc change:** &lt;concrete instruction change or addition&gt;

...

## 5. Usability / Clarity Issues

1. **[High] &lt;Issue title&gt;**
   - **Context:** &lt;heading / area&gt;
   - **Problem:** &lt;what's confusing or missing&gt;
   - **Suggestion:** &lt;how to clarify&gt;

...

## 6. Consistency / Versioning

- Note any mismatches with current MCK behaviour, CRD names, etc.

## 7. Successful Parts

- List the steps that worked as documented, to provide balanced feedback and explicit confirmation.

## 8. Additional Notes

- Any environment-specific quirks that might be worth incorporating as doc tips, as long as they are generally applicable (e.g., common K3s/K3d considerations).
```

---

## 8. Cleanup Behaviour

- **Default**: The skill tries to leave the cluster in a **clean-ish state**, but **does not guarantee full cleanup** (helpful for post-mortem debugging).
- For doc flows that explicitly show corresponding cleanup steps, the skill:
  - Executes those cleanup steps (unless a critical error suggests you may want artifacts preserved).
  - Records cleanup results in the report (`Successful`, `Partially successful`, `Failed`).
- Cleanup failures themselves are logged as **non-critical issues** unless they indicate bigger doc problems.

---

## Notes on Scope & Limitations

- **Version**: The skill only targets the **current** MCK docs version (`v1.7.0 (current)` at the time of writing) and does not attempt to test past versions.
- **Local vs. Cloud environments**:
  - Some differences between local K3d and production clusters (e.g., LoadBalancer behaviour, storage classes) may require interpreting “equivalent” behaviour.
  - When exact reproduction isn’t possible, the report will **call this out explicitly** and still suggest doc changes where relevant.
- **Non-idempotent flows**:
  - If a doc assumes a **fresh cluster / namespace**, repeated tests may produce different results (resources already exist, etc.).
  - The skill will highlight where the docs would benefit from clarifying idempotency and pre-existing resources.

---

## How You Can Extend or Tune This Skill

- Add **allow/deny lists of sections** (e.g., always treat `Quick Start` differently).
- Configure **timeouts** for pod readiness and resource creation.
- Tag some steps as “**don’t run automatically**” (e.g., very destructive examples) and only validate them syntactically and via dry-run.
- Enrich the report with **links to internal Jira projects or doc repositories** where you open follow-up tickets or PRs.

