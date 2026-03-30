#!/usr/bin/env python3

import os
import sys

try:
    import ROOT
except ImportError:
    sys.exit("PyROOT not found – source your ROOT setup and try again.")

ROOT.gROOT.SetBatch(True)
ROOT.gErrorIgnoreLevel = ROOT.kWarning

# ── Paths ──────────────────────────────────────────────────────────────────────
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = "/media/danbiajujumiguel/T7/ttbar_BH_analysis/output"

FILES = {
    "pqcd":       os.path.join(DATA_DIR, "analysis_pqcd_NLO_100tev_5M_converted.root"),
    "tW_top":     os.path.join(DATA_DIR, "analysis_single_top_tWchannel_top_converted.root"),
    "tW_antitop": os.path.join(DATA_DIR, "analysis_single_top_tWchannel_antitop_converted.root"),
    "bh":         os.path.join(DATA_DIR, "analysis_100tev_n6_md4_mbh8_converted.root"),
}

# ── Histograms to plot  {internal_name: axis_title} ───────────────────────────
HISTOGRAMS = {
    "h_top_pt": {
        "xtitle": "p_{T}^{top}  [GeV]",
        "ytitle": "d #sigma  / dp_{T}^{top} [pb/GeV]",
        "xmin":   0.0,
        "xmax":   4000.0,
        "ymin":   1e-5,
        "ymax":   1e10,
        "rebin":  4,           # merge 4 bins → 40 GeV/bin  (original: 4000/100=40)
        "logy":   True,
    },
    "h_ntop": {
        "xtitle": "N_{top}",
        "ytitle": "d #sigma  / dN_{top} [pb]",
        "xmin":   -0.5,
        "xmax":    6.5,
        "ymin":   1e-5,
        "ymax":   1e10,
        "rebin":  1,
        "logy":   True,
    },
}

# ── PRD-style global settings ─────────────────────────────────────────────────
def set_prd_style():
    s = ROOT.gStyle
    # Canvas / pad
    s.SetCanvasColor(0)
    s.SetPadColor(0)
    s.SetPadBorderMode(0)
    s.SetCanvasBorderMode(0)
    s.SetFrameBorderMode(0)
    # Font: Times New Roman (132 = Times, precision 2)
    FONT = 132
    s.SetTextFont(FONT)
    s.SetLabelFont(FONT, "xyz")
    s.SetTitleFont(FONT, "xyz")
    s.SetTitleFont(FONT, "")
    s.SetLegendFont(FONT)
    # Sizes
    s.SetTextSize(0.05)
    s.SetLabelSize(0.048, "xyz")
    s.SetTitleSize(0.052, "xyz")
    s.SetTitleOffset(1.20, "x")
    s.SetTitleOffset(1.35, "y")
    # Ticks on all sides, pointing inward
    s.SetPadTickX(1)
    s.SetPadTickY(1)
    # No stat box, no histogram title
    s.SetOptStat(0)
    s.SetOptTitle(0)
    # Margins
    s.SetPadLeftMargin(0.16)
    s.SetPadBottomMargin(0.14)
    s.SetPadRightMargin(0.05)
    s.SetPadTopMargin(0.06)
    # Error bar end-caps
    s.SetEndErrorSize(4)
    # Legend
    s.SetLegendBorderSize(1)
    s.SetLegendFillColor(0)
    # Grid (light horizontal only)
    s.SetPadGridY(False)
    s.SetPadGridX(False)

set_prd_style()

# ── Colour / style definitions ─────────────────────────────────────────────────
# Background fills use TColor  (solid, semi-transparent not needed for PRD)
C_PQCD      = ROOT.TColor.GetColor("#2166AC")   # steel blue
C_TW        = ROOT.TColor.GetColor("#D6604D")   # burnt orange
C_BH        = ROOT.TColor.GetColor("#1A1A1A")   # near-black (signal line)
C_BH_FILL   = ROOT.TColor.GetColor("#555555")   # grey fill for BH band

def open_hist(filepath, hname, tag):
    """Open a TH1F from file and return a detached clone."""
    f = ROOT.TFile.Open(filepath)
    if not f or f.IsZombie():
        sys.exit(f"Cannot open {filepath}")
    h = f.Get(hname)
    if not h:
        sys.exit(f"Histogram '{hname}' not found in {filepath}")
    hc = h.Clone(f"{hname}_{tag}")
    hc.SetDirectory(0)   # detach from file
    f.Close()
    return hc

# ── Main loop over histograms ─────────────────────────────────────────────────
for hname, cfg in HISTOGRAMS.items():

    # ── Load & rebin ──────────────────────────────────────────────────────────
    h_pqcd      = open_hist(FILES["pqcd"],       hname, "pqcd")
    h_tW_top    = open_hist(FILES["tW_top"],     hname, "twtop")
    h_tW_anti   = open_hist(FILES["tW_antitop"], hname, "twanti")
    h_bh        = open_hist(FILES["bh"],         hname, "bh")

    rb = cfg["rebin"]
    for h in (h_pqcd, h_tW_top, h_tW_anti, h_bh):
        if rb > 1:
            h.Rebin(rb)

    # Sum tW top + antitop → single background component
    h_tW = h_tW_top.Clone(f"{hname}_tW")
    h_tW.SetDirectory(0)
    h_tW.Add(h_tW_anti)

    # ── Style: pQCD  ──────────────────────────────────────────────────────────
    h_pqcd.SetFillColor(C_PQCD)
    h_pqcd.SetLineColor(C_PQCD)
    h_pqcd.SetLineWidth(1)
    h_pqcd.SetFillStyle(1001)

    # ── Style: tW  ────────────────────────────────────────────────────────────
    h_tW.SetFillColor(C_TW)
    h_tW.SetLineColor(C_TW)
    h_tW.SetLineWidth(1)
    h_tW.SetFillStyle(1001)

    # ── Style: BH signal  ─────────────────────────────────────────────────────
    h_bh.SetLineColor(C_BH)
    h_bh.SetLineWidth(3)
    h_bh.SetLineStyle(2)      # dashed
    h_bh.SetFillStyle(0)

    # ── THStack ───────────────────────────────────────────────────────────────
    stack = ROOT.THStack(f"stack_{hname}", "")
    stack.Add(h_tW)          # bottom layer
    stack.Add(h_pqcd)        # top layer (larger yield)

    # Sum of all backgrounds (for y-axis range)
    h_bkg_total = h_pqcd.Clone(f"{hname}_bkgtotal")
    h_bkg_total.SetDirectory(0)
    h_bkg_total.Add(h_tW)

    # ── Canvas ────────────────────────────────────────────────────────────────
    cname  = f"c_{hname}"
    canvas = ROOT.TCanvas(cname, cname, 750, 680)
    canvas.cd()

    # ── Draw stack ────────────────────────────────────────────────────────────
    stack.Draw("HIST")

    # Axis cosmetics (must be set after Draw)
    xax = stack.GetXaxis()
    yax = stack.GetYaxis()
    FONT = 132
    xax.SetTitle(cfg["xtitle"])
    yax.SetTitle(cfg["ytitle"])
    xax.SetTitleFont(FONT);   xax.SetLabelFont(FONT)
    yax.SetTitleFont(FONT);   yax.SetLabelFont(FONT)
    xax.SetTitleSize(0.052);  xax.SetLabelSize(0.048)
    yax.SetTitleSize(0.052);  yax.SetLabelSize(0.048)
    xax.SetTitleOffset(1.15); yax.SetTitleOffset(1.40)
    xax.SetRangeUser(cfg["xmin"], cfg["xmax"])
    xax.SetNdivisions(510)
    yax.SetNdivisions(505)
    yax.SetMaxDigits(4)

    # Y-axis range
    ymax_bkg = h_bkg_total.GetMaximum()
    ymax_bh  = h_bh.GetMaximum()
    ymax     = max(ymax_bkg, ymax_bh)
    if cfg["logy"]:
        canvas.SetLogy(True)
        # Find non-zero minimum
        ymin = 1e9
        for b in range(1, h_bkg_total.GetNbinsX() + 1):
            v = h_bkg_total.GetBinContent(b)
            if v > 0:
                ymin = min(ymin, v)
        if ymin == 1e9:
            ymin = 0.1
        stack.SetMinimum(ymin * 0.0003)
        stack.SetMaximum(ymax * 18000.0)
    else:
        stack.SetMinimum(cfg["ymin"])
        stack.SetMaximum(cfg["ymax"])

    # Redraw stack with updated axes
    stack.Draw("HIST")

    # ── Draw BH signal on top ─────────────────────────────────────────────────
    h_bh.Draw("HIST SAME")

    # ── Integrals (normalisation) for verification ────────────────────────────
    n_pqcd  = h_pqcd.Integral()
    n_tW    = h_tW.Integral()
    n_bh    = h_bh.Integral()
    n_bkg   = n_pqcd + n_tW

    # Print to terminal for cross-check
    print(f"\n[{hname}]  Normalisation check:")
    print(f"  pQCD NLO          : {n_pqcd:10.2f} events")
    print(f"  tW (t + t-bar)    : {n_tW:10.2f} events")
    print(f"  Total background  : {n_bkg:10.2f} events")
    print(f"  BH signal         : {n_bh:10.2f} events")

    # ── Legend ────────────────────────────────────────────────────────────────
    leg = ROOT.TLegend(0.38, 0.57, 0.92, 0.91)
    leg.SetTextFont(FONT)
    leg.SetTextSize(0.032)
    leg.SetBorderSize(0)
    leg.SetFillColor(ROOT.kWhite)
    leg.SetFillStyle(1001)
    leg.SetNColumns(1)
    leg.AddEntry(h_bh,
        "BH  (n=6, M_{D}=4 TeV, M_{BH}=8 TeV)", "l")
    leg.AddEntry(ROOT.nullptr,
        f"    [N = {n_bh:.1f}]", "")
    leg.AddEntry(h_pqcd,
        f"pQCD NLO (t#bar{{t}})  [N={n_pqcd:.1f}]",                   "f")
    leg.AddEntry(h_tW,
        f"tW channel (t+#bar{{t}})  [N={n_tW:.1f}]",                  "f")
    # Total background entry (no marker, text only)
    leg.AddEntry(ROOT.nullptr,
        f"Total bkg:  N = {n_bkg:.1f}", "")
    leg.Draw()

    # ── ATLAS/PRD-style label ─────────────────────────────────────────────────
    label = ROOT.TLatex()
    label.SetNDC(True)
    label.SetTextFont(FONT)

    label.SetTextSize(0.047)
    label.SetTextAlign(11)
    label.DrawLatex(0.17, 0.95,
        "pp  #rightarrow  t#bar{t} | #sqrt{s} = 100 TeV")

    label.SetTextSize(0.040)
    label.SetTextColor(ROOT.TColor.GetColor("#444444"))
    label.DrawLatex(0.17, 0.88,
        "BlackMax")

    # ── Save ─────────────────────────────────────────────────────────────────
    outname = os.path.join(SCRIPT_DIR, f"stack_{hname}.pdf")
    canvas.SaveAs(outname)
    print(f"Saved: {outname}")

    # Cleanup
    canvas.Close()

print("\nDone.")
