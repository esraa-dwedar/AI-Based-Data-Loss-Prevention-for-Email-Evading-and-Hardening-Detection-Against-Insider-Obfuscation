"""Figures of a run, drawn by metrics.py from its tables: figures/*.png in the run folder.

  roc.png                    ROC curves on the clean out-of-fold emails, one panel per pipeline, first seed
  operating_points.png       detection and false-alarm rate of every deployed setting, with 95% intervals
  attacked_detection.png     attacked detection by attack and pipeline, without a defence and with norm+adv
  precision_prevalence.png   precision of every deployed pipeline if 0.1% to 50% of all email is sensitive

Every pipeline has a panel of its own instead of a colour, because there are more pipelines than colours that
colour-blind readers can tell apart. Defences differ in colour and in marker.
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt     # noqa: E402
import numpy as np                  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402


# as in the tables; an unknown pipeline keeps its id
ORDER = ["regex", "decode+regex", "presidio", "decode+presidio", "regex+presidio", "detect_secrets", "trufflehog", "gliner_pii", "tfidf",
         "tagger", "regex+tagger", "regex+tagger+tfidf", "llm_zero_shot", "llm_few_shot"]
NAMES = {"regex": "Regex", "presidio": "Presidio", "tfidf": "TF-IDF", "tagger": "RoBERTa tagger", "regex+presidio": "Regex + Presidio",
         "regex+tagger": "Regex + tagger", "regex+tagger+tfidf": "Regex + tagger + TF-IDF", "decode+regex": "Decoding + Regex",
         "decode+presidio": "Decoding + Presidio", "detect_secrets": "detect-secrets", "trufflehog": "TruffleHog", "gliner_pii": "GLiNER",
         "llm_zero_shot": "LLM, zero-shot", "llm_few_shot": "LLM, few-shot"}
INK, SOFT, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE = "#257de0"
DEFENCE = {"none": (INK, "o"), "norm": (BLUE, "s"), "adv": ("#f47230", "^"), "norm+adv": ("#00b894", "D")}
BLUES = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
STYLE = {"font.size": 11, "axes.titlesize": 11, "figure.labelsize": 11, "axes.edgecolor": AXIS, "axes.labelcolor": SOFT, "text.color": INK, "xtick.color": SOFT,
         "ytick.color": SOFT, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
         "axes.spines.right": False, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 300}
WIDTH = 11.6            # inches, the same for every figure, so that text has the same size in the report


def _panels(n, size=(2.9, 2.8), columns=4):
    columns = min(n, columns)
    size = (WIDTH / columns, size[1])
    rows = math.ceil(n / columns)
    fig, axes = plt.subplots(rows, columns, figsize=(size[0] * columns, size[1] * rows), sharex=True, sharey=True, squeeze=False,
                             layout="constrained")
    for ax in axes.flat[n:]:
        ax.set_visible(False)
    for i in range(columns):            # tick labels also above an empty last cell
        axes.flat[n - 1 - i].xaxis.set_tick_params(labelbottom=True)
    return fig, list(axes.flat[:n])


def _pipelines(table):
    """Pipelines in the order of the report tables."""
    return sorted(dict.fromkeys(table["pipeline"]), key=lambda p: ORDER.index(p) if p in ORDER else len(ORDER))


def _legend(fig, defences, **line):
    handles = [plt.Line2D([], [], color=DEFENCE[d][0], marker=DEFENCE[d][1], label=d, markersize=7, **line) for d in defences]
    fig.legend(handles=handles, loc="outside upper left", ncols=len(handles), title="Defence", title_fontsize=11, alignment="left")


def roc(table, keep):
    names = [p for p in _pipelines(table) if keep.get((p, "none"), {}).get("roc")]
    if not names:
        return None
    fig, axes = _panels(len(names))
    curves = {p: keep[p, "none"]["roc"][0] for p in names}
    for ax, p in zip(axes, names):
        for q in names:
            if q != p:
                ax.plot(100 * curves[q][0][0], 100 * curves[q][1][0], color="#dcdcdc", lw=1)
        ax.plot([0, 100], [0, 100], color=AXIS, lw=0.8, ls=":")
        ax.plot(100 * curves[p][0][0], 100 * curves[p][1][0], color=BLUE, lw=2)
        x = keep[p, "none"]["point"]
        ax.plot(100 * x["fpr_level"], 100 * x["tpr"], "o", color=INK, ms=6, mec="white", mew=1.5)
        ax.set_title(f"{NAMES.get(p, p)}: AUROC {float(np.ravel(x['auroc'])[0]):.2f}", loc="left")
        ax.set(xlim=(-2, 102), ylim=(-2, 102))
    fig.supxlabel("False-alarm rate, level-based (% of normal emails)", color=SOFT)
    fig.supylabel("Sensitive emails detected (%)", color=SOFT)
    fig.legend(handles=[plt.Line2D([], [], color=BLUE, lw=2, label="this pipeline"), plt.Line2D([], [], color="#dcdcdc", lw=1.5, label="the others"),
                        plt.Line2D([], [], color=INK, marker="o", ls="", label="deployed threshold")], loc="outside upper left", ncols=3)
    return fig


def operating_points(table):
    names, defences = _pipelines(table), [d for d in DEFENCE if d in set(table["defence"])]
    fig, axes = _panels(len(names))
    for ax, p in zip(axes, names):
        for r in table[table["pipeline"] == p].itertuples():
            if r.defence not in DEFENCE:
                continue
            c, marker = DEFENCE[r.defence]
            ax.errorbar(100 * r.fpr, 100 * r.tpr, xerr=[[100 * max(r.fpr - r.fpr_low, 0)], [100 * max(r.fpr_high - r.fpr, 0)]],
                        yerr=[[100 * max(r.tpr - r.tpr_low, 0)], [100 * max(r.tpr_high - r.tpr, 0)]], fmt=marker, color=c, ms=8, mec="white",
                        mew=1.2, elinewidth=1.4)
        ax.set_title(NAMES.get(p, p), loc="left")
        ax.set_ylim(0, 102)
    axes[0].set_xlim(left=0)
    _legend(fig, defences, ls="")
    fig.supxlabel("False-alarm rate, action-based (% of normal emails), with 95% CI", color=SOFT)
    for ax in axes[::4]:
        ax.set_ylabel("Detected (%)", color=SOFT)
    return fig


def attacked_detection(by_id):
    order = by_id.drop_duplicates("attack_id")
    split_rank = {"train": 0, "heldout_v1": 1, "post_freeze": 2}
    order = order.assign(r=order["attack_split"].map(split_rank).fillna(3), h=~order["human_decodable"].astype(bool)).sort_values(["h", "r", "attack_id"])
    ids, names = list(order["attack_id"]), _pipelines(by_id)
    shown = [d for d in ("none", "norm+adv") if d in set(by_id["defence"])]
    has = {d: [p for p in names if len(by_id[(by_id.pipeline == p) & (by_id.defence == d)])] for d in shown}
    fig, axes = plt.subplots(len(shown), 1, figsize=(WIDTH, 1.5 + 0.42 * sum(map(len, has.values())) + 0.9 * len(shown)),
                             gridspec_kw=dict(height_ratios=[len(has[d]) + 0.01 for d in shown]), squeeze=False, layout="constrained")
    image = None
    for ax, d in zip(axes[:, 0], shown):
        g = by_id[by_id["defence"] == d].pivot(index="pipeline", columns="attack_id", values="attacked_detection_rate").reindex(index=has[d], columns=ids)
        image = ax.pcolormesh(100 * g.to_numpy(float), cmap=BLUES, vmin=0, vmax=100, edgecolors="white", linewidth=2)
        for (i, j), v in np.ndenumerate(100 * g.to_numpy(float)):
            if np.isfinite(v):
                ax.text(j + 0.5, i + 0.5, f"{v:.0f}", ha="center", va="center", fontsize=9, color="white" if v > 55 else INK)
        ax.set_yticks(np.arange(len(has[d])) + 0.5, [NAMES.get(p, p) for p in has[d]]); ax.invert_yaxis(); ax.grid(False)
        ax.set_xticks(np.arange(len(ids)) + 0.5, ids); ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title("No defence" if d == "none" else "norm+adv (trained pipelines only)", loc="left", pad=24 if d == shown[0] else 8)
    block = order["attack_split"].where(~order["h"], "not readable by a person").tolist()
    names_of = {"train": "used in adv training", "heldout_v1": "held out", "post_freeze": "post-freeze"}
    for b in dict.fromkeys(block):
        at = [i for i, x in enumerate(block) if x == b]
        axes[0, 0].text(at[0] + 0.05, -0.12, names_of.get(b, b), fontsize=9.5, color=SOFT, va="bottom")
        if at[0]:
            for ax in axes[:, 0]:
                ax.axvline(at[0], color=INK, lw=1.2)
    axes[-1, 0].set_xlabel("Attack")
    fig.colorbar(image, ax=axes[:, 0], label="Attacked emails still detected (%)", shrink=0.8, pad=0.01)
    return fig


def precision_prevalence(table, keep):
    pi = np.logspace(-3, np.log10(0.5), 60)
    names, defences = _pipelines(table), [d for d in ("none", "norm+adv") if d in set(table["defence"])]
    fig, axes = _panels(len(names))
    for ax, p in zip(axes, names):
        for d in defences:
            k = keep.get((p, d))
            if not k:
                continue
            at = lambda tpr, fpr: pi * tpr / np.where(pi * tpr + (1 - pi) * fpr > 0, pi * tpr + (1 - pi) * fpr, np.nan)
            draws = at(np.asarray(k["tpr"])[:, None], np.asarray(k["fpr"])[:, None])
            low, high = np.nanquantile(draws, [0.025, 0.975], axis=0)
            c = DEFENCE[d][0]
            ax.fill_between(100 * pi, 100 * low, 100 * high, color=c, alpha=0.15, lw=0)
            ax.plot(100 * pi, 100 * at(float(np.ravel(k["point"]["tpr"])[0]), float(np.ravel(k["point"]["fpr"])[0])), color=c, lw=2,
                    ls="-" if d == "none" else "--")
        ax.set_title(NAMES.get(p, p), loc="left")
        ax.set(xscale="log", ylim=(0, 102))
        ax.set_xticks([0.1, 1, 10, 50], ["0.1", "1", "10", "50"]); ax.minorticks_off()
    if len(defences) > 1:
        fig.legend(handles=[plt.Line2D([], [], color=DEFENCE[d][0], lw=2, ls="-" if d == "none" else "--", label=d) for d in defences],
                   loc="outside upper left", ncols=2, title="Defence", title_fontsize=11, alignment="left")
    fig.supxlabel("Share of all email that is sensitive (%, log scale)", color=SOFT)
    fig.supylabel("Alarms that are real (%, 95% CI)", color=SOFT)
    return fig


def v1_v2(table):
    """v1's published clean results and v2's, with their intervals: one panel per metric, one row per pipeline."""
    metrics, order = list(dict.fromkeys(table["metric"])), list(dict.fromkeys(table["pipeline"]))
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, len(metrics), figsize=(WIDTH, 1.3 + 0.55 * len(order)), sharey=True, squeeze=False, layout="constrained")
        for ax, m in zip(axes[0], metrics):
            for r in table[table["metric"] == m].itertuples():
                y = order.index(r.pipeline)
                for v, dy, c, marker in (("v1", -0.15, SOFT, "o"), ("v2", 0.15, BLUE, "s")):
                    x, low, high = (getattr(r, v + s) for s in ("", "_low", "_high"))
                    ax.plot([low, high], [y + dy] * 2, color=c, lw=2, solid_capstyle="butt")
                    ax.plot(x, y + dy, marker, color=c, ms=6)
                    for end in (low, high):         # end marks, so that a narrow interval still shows beside the point
                        ax.plot([end, end], [y + dy - 0.11, y + dy + 0.11], color=c, lw=1.5)
            ax.set_title(m, loc="left")
            ax.set_xlim(-0.02, 1.02)
            ax.grid(axis="y", visible=False)
        axes[0, 0].set_yticks(range(len(order)), [NAMES.get(p, p) for p in order])
        axes[0, 0].set_ylim(len(order) - 0.5, -0.5)
        fig.legend(handles=[plt.Line2D([], [], color=c, marker=k, lw=2, ms=6, label=l) for c, k, l in
                            ((SOFT, "o", "v1, one test split"), (BLUE, "s", "v2, cross-validation"))], loc="outside upper left", ncols=2)
    return fig


def save(fig, path):
    with plt.rc_context(STYLE):
        fig.savefig(path)
    plt.close(fig)


def draw(run, tables, keep):
    out = run / "figures"
    out.mkdir(exist_ok=True)
    with plt.rc_context(STYLE):
        figs = dict(roc=roc(tables["clean_cv"], keep), operating_points=operating_points(tables["clean_cv"]),
                    precision_prevalence=precision_prevalence(tables["clean_cv"], keep))
        if "attacks_by_id" in tables:
            figs["attacked_detection"] = attacked_detection(tables["attacks_by_id"])
        for name, fig in figs.items():
            if fig is not None:
                fig.savefig(out / f"{name}.png")
                plt.close(fig)
