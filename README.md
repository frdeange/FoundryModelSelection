# 🛡️ Darktrace · Azure AI Demos

> Demo app for the **Darktrace** client. Showcases **three different ways** of consuming Azure AI models, from the bare-minimum SDK call to a fully governed gateway with per-tier policies.
>
> Multi-page **Streamlit** UI with a dark theme inspired by darktrace.com 💠.

---

## 🎯 The three options

| # | 🧭 Option | 💡 What it gives you |
|---|-----------|----------------------|
| 1 | 🧪 **Simple Client** | A single client that calls **whichever model you pick at runtime**. |
| 2 | 🤖 **Model Router** | A Foundry deployment that **chooses the best model for you**, transparently. |
| 3 | 🌐 **API Gateway (APIM)** | A unified endpoint that adds **policies, auth, quotas and per-tier control** in front of the LLMs. |

> 💡 **Key design point**: the dev team's code is **practically identical** in all three options.
> The same `AIProjectClient.get_openai_client(...)` call is used; only the `base_url` changes
> (Foundry direct → APIM) and, in option 3, an extra subscription-key header is sent.

---

### 🧪 Option 1 · Simple Client

The most direct way to talk to Azure AI Foundry.

- 🔌 A standard `AIProjectClient` → `get_openai_client()` and a `responses.create(model=..., input=...)`.
- 🎛️ The **caller decides at runtime** which model to use (`gpt-5.2`, `gpt-4.1-mini`, `DeepSeek-V4-Flash`, `grok-4-20-non-reasoning`, ...).
- ⚠️ **Prerequisite**: every model you want to invoke must be **deployed beforehand** in your Foundry resource, and the deployment name has to match the `model=` argument.
- 🧱 Pros: zero infrastructure. Cons: the application code is the one choosing the model, and it has to know which deployments exist.

📄 Standalone example: [`examples/simple_client.py`](examples/simple_client.py)

```bash
python examples/simple_client.py
```

---

### 🤖 Option 2 · Model Router

A special Foundry deployment that **routes the request automatically** to the most suitable underlying model.

- 🧠 You target a single deployment (`model-router`) — Foundry picks the best model behind the scenes (cost / quality / latency tradeoff).
- ♻️ **Consumed exactly like any other model**: the SDK call is identical to Option 1. Only the deployment name changes.
- 📊 The actual model that answered is returned in `response.model`, so you can observe the routing decision.
- 🧱 Pros: the application stops caring about model selection. Cons: you still need the router deployment configured in Foundry.

📄 Standalone example: [`examples/router_client.py`](examples/router_client.py) — same as Option 1 but always uses the router.

```bash
python examples/router_client.py
```

🖥️ Streamlit demo: page [`pages/1_🤖_Model_Router.py`](pages/1_🤖_Model_Router.py) — shows the routed model, token usage and latency per call.

---

### 🌐 Option 3 · API Gateway (APIM)

Put **Azure API Management** in front of Foundry to centralise a single endpoint and apply policies.

- 🚪 One URL for the dev team, regardless of how many models / deployments / regions live behind it.
- 🔐 APIM authenticates to Foundry with its **System-Assigned Managed Identity** — no Foundry keys are stored in the gateway.
- 🛡️ Policies (XML) let you rewrite paths, enforce subscriptions, gate models per tier, throttle, log, etc.

This repo ships **two flavours** of the gateway, demoed as two Streamlit pages:

| 🧩 Flavour | 🛣️ APIM path | 🔑 Subscription | 🎬 Demo |
|------------|-------------|----------------|---------|
| **Open gateway** | `/smartai` | ❌ Not required | [`pages/2_🌐_APIM.py`](pages/2_🌐_APIM.py) — the policy reads `model` from the body, rewrites the URI to the Azure-OpenAI deployment path and forwards to Foundry. |
| **Paid gateway with tiers** | `/paysmartai` | ✅ Required (`Ocp-Apim-Subscription-Key`) | [`pages/3_🔐_APIM_Subscriptions.py`](pages/3_🔐_APIM_Subscriptions.py) — two subscriptions: 🟢 **FULL** (any model) and 🔒 **LIMITED** (only `gpt-4.1-mini`; anything else returns `403 model_not_allowed_for_tier`). |

🧱 Pros: governance, observability, per-customer control. Cons: extra Azure resource to operate and policies to maintain.

---

## 📂 Repository layout

```
.
├── app.py                          # 🏠 Streamlit home + navigation
├── pages/
│   ├── 1_🤖_Model_Router.py        # Option 2 demo
│   ├── 2_🌐_APIM.py                # Option 3 — open gateway
│   └── 3_🔐_APIM_Subscriptions.py  # Option 3 — paid gateway with tiers
├── src/                            # Shared helpers for the Streamlit app
│   ├── foundry.py                  # Foundry SDK client (Option 2)
│   ├── apim.py                     # Same SDK pattern, base_url → APIM (Option 3)
│   └── ui.py                       # UI / theming helpers
├── examples/                       # 🧪 Standalone, copy-pasteable scripts
│   ├── simple_client.py            # Option 1
│   └── router_client.py            # Option 2
├── apim-policies/
│   ├── smartai-policy.xml          # Policy for /smartai
│   └── paysmartai-policy.xml       # Policy for /paysmartai (subscription + tier)
├── .streamlit/config.toml          # 🎨 Dark theme
├── requirements.txt
├── .env / .env.example
└── README.md
```

---

## ⚙️ Local setup

```bash
# 1️⃣  Install deps (Python 3.10+)
pip install -r requirements.txt

# 2️⃣  Configure credentials
cp .env.example .env
#    Edit .env: paste the APIM subscription keys once you create them.

# 3️⃣  Authenticate against Foundry
az login
#    The account needs the "Azure AI User" role on the Foundry resource.

# 4️⃣  Run the Streamlit demo
streamlit run app.py
#    …or try the standalone scripts:
python examples/simple_client.py
python examples/router_client.py
```

🌐 Open <http://localhost:8501>. Use the sidebar to switch between demos.

---

## ☁️ Azure API Management portal setup (Option 3)

### ✅ Foundry prerequisites

- The 5 deployments exist in your Foundry resource and the names match `.env`:
  `model-router`, `gpt-5.2`, `gpt-4.1-mini`, `DeepSeek-V4-Flash`, `grok-4-20-non-reasoning`.

### 🪪 Enable Managed Identity on APIM and grant access on Foundry

1. Portal → your **APIM** → **Settings · Managed identities** → enable **System-assigned**.
2. Go to the **Azure AI Foundry** resource → **Access control (IAM)** → **+ Add role assignment**.
3. Role: **Azure AI User** (or **Cognitive Services OpenAI User**) → assignee: the APIM identity.

> 🔓 This is what lets the policies use `<authentication-managed-identity resource="https://cognitiveservices.azure.com" />` without storing Foundry keys in APIM.

### 🆕 Create the two APIs

Portal → APIs → **+ Add API → HTTP**:

| API display name | API URL suffix | Subscription required |
|------------------|---------------|----------------------|
| Smart AI (open)  | `smartai`     | ❌ **No**  |
| Smart AI (paid)  | `paysmartai`  | ✅ **Yes** |

In **each** API add a **single operation**:

- 🏷️ Display name: `Chat completions`
- 📮 Method: `POST`
- 🔗 URL template: `/chat/completions`   ← no path parameters; the model travels in the body

### 📤 Upload the policies

For each API:

1. **Design** tab → select **All operations** → `</>` icon in *Inbound processing*.
2. Paste the corresponding XML:
   - 📄 [`apim-policies/smartai-policy.xml`](apim-policies/smartai-policy.xml)
   - 📄 [`apim-policies/paysmartai-policy.xml`](apim-policies/paysmartai-policy.xml)
3. (Optional) adjust `<set-backend-service base-url="..."/>` if your Foundry hostname differs.

### 🎟️ Create the subscriptions (only for `paysmartai`)

1. APIM → **Subscriptions** → **+ Add subscription**.
2. Create two, scoped to the *Smart AI (paid)* API, with these exact **Names** (which become the Subscription Id):
   - 🟢 `darktrace-full`
   - 🔒 `darktrace-limited`
3. Copy each **Primary key** into `.env`:
   ```env
   APIM_SUB_KEY_FULL=<primary key of darktrace-full>
   APIM_SUB_KEY_LIMITED=<primary key of darktrace-limited>
   ```

> ⚠️ If you name the subscriptions differently, edit `paysmartai-policy.xml` and replace the
> literals `"darktrace-full"` / `"darktrace-limited"` with your actual Subscription Ids.

### 🧯 Smoke test from the APIM portal

Inside each API → **Test** tab → `Chat completions`:

- 📦 Body:
  ```json
  {"model":"gpt-4.1-mini","messages":[{"role":"user","content":"Hello"}]}
  ```
- 🚫 For `paysmartai`, pick a subscription. To verify tier enforcement, send `"model":"gpt-5.2"`
  with the LIMITED subscription → expect `403 model_not_allowed_for_tier`.

---

## 🩺 Troubleshooting

- 🔐 **`DefaultAzureCredential` fails locally** → run `az login` and confirm with `az account show`.
- 🚪 **APIM returns 401 to the backend** → APIM's Managed Identity is likely missing the role on Foundry.
- 🤖 **`model-router` not in the response** → confirm the deployment name matches `FOUNDRY_DEPLOYMENT_ROUTER` in `.env`.
- 🐢 **First call is slow** → cold-start (token acquisition + routing). Subsequent calls reuse the cached client.

---

## 🔄 Data flow summary

```
┌──────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Caller      │──1──▶  Foundry SDK │────▶│ Azure Foundry   │   Option 1 🧪
│ picks model  │     │  (Project)   │     │  {model}        │
└──────────────┘     └──────────────┘     └─────────────────┘

┌──────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Caller      │──2──▶  Foundry SDK │────▶│ Azure Foundry   │   Option 2 🤖
│              │     │  (Project)   │     │  /model-router  │
└──────────────┘     └──────────────┘     └─────────────────┘

┌──────────────┐     ┌────────────────┐   ┌─────────────────┐
│  Caller      │──3──▶ APIM gateway   │MI▶│ Foundry deploy │   Option 3 🌐
│ (+ sub key)  │     │ + policies     │   │  {model}        │
└──────────────┘     └────────────────┘   └─────────────────┘
                       │ 🚫 403 if LIMITED tier + model ≠ gpt-4.1-mini
```
