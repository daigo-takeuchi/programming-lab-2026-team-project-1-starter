"""リアルデータ発展演習（v1.2 候補）の前処理：公開データ → 学生向けの小さな CSV（教員用）

入力（Git 管理外。--raw-dir で場所を指定する。scripts/download_real_data.py で取得できる）:
    ctu13/scenario11_botnet52/capture20110818-2.binetflow
        CTU-13 Scenario 11（CTU-Malware-Capture-Botnet-52）の双方向フロー（Argus）とラベル。CC BY。
    nasa_http/NASA_access_log_Jul95.gz
        NASA-HTTP（Kennedy Space Center の WWW サーバー、1995 年 7 月）のアクセスログ。"freely redistributed"。

出力（data/ の下。学生に配布する）:
    data/c1a/network_flows_small.csv     CTU-13：2011-08-18 15:47:00〜15:54:15 のフロー（Real-Small）
    data/c1a/network_flows_extended.csv  CTU-13：記録の全時間 15:39:35〜15:55:46 のフロー（Real-Extended）
    data/c1a/network_flows_window.csv    CTU-13：2011-08-18 15:52:00〜15:55:00 の**全フロー**（Traffic Dataset。間引きなし）
    data/c1e/data_transfer_small.csv     network_flows_small と同じフローを、送信量（SrcBytes）の形にしたもの
    data/c1c/web_access_log_small.csv    NASA：1995-07-13 09:30:00〜09:50:00（-04:00）のリクエスト（Real-Small）
    data/c1c/web_access_log_extended.csv NASA：1995-07-13 06:00:00〜10:00:00（-04:00）のリクエスト（Real-Extended）
  教員用（--private-dir。配布しない）:
    anonymization_map_ctu13.csv          匿名 ID（host-#####）と元の値の対応表
    anonymization_map_ctu13_window.csv   Traffic Dataset の匿名 ID（node-#####）と元の値の対応表
    preprocess_report.json  件数・除外件数・ラベル別件数

方針（docs/real_data_preprocessing.md に詳しく書く）:
- 原典にない情報を作らない。原典のラベルを変えない（Background は "unknown"。正常とみなさない）。
- IP アドレス・ホスト名は、秘密の salt を使った HMAC-SHA256 の順位で host-00001（Traffic Dataset は node-00001）に置き換える
  （同じ値は同じ ID。ID の番号は時刻・ラベルと関係しない）。salt と対応表は教員の非公開領域に置く。
- CTU-13 の行数を減らすときは「送信元ホスト単位」で選ぶ（選んだホストのフローは窓の中ですべて残す）。
  ラベルが Normal・Botnet のフローを送信元とするホストは必ず残す。Background だけのホストは、
  公開の seed（SAMPLE_SEED）とアドレスから決まる値で決定的に選ぶ。→ ホストごとの回数・時系列は正確なまま。
- ICMP などポート番号のない通信は src_port・dst_port を -1 にする（原典の欄は ICMP の type/code で、ポートではない）。
- Traffic Dataset（network_flows_window.csv）は連続した時間窓の全フロー（unknown を含め間引かない）。
  匿名 ID は別の名前（node-#####）で、窓の中のアドレスだけで順位を付ける（Evaluation Dataset の host-##### とは
  対応しない。2 つのデータを混ぜて使わないため）。
- NASA の接続元（IP アドレス・ホスト名）は**出力しない**（v1.2 候補 r2 から）。提供者の求め
  "Please do not however attempt any analysis beyond general traffic patterns." に合わせ、利用者単位の分析を
  できないようにする。件数だけを報告に記録する。
- NASA の URL のパスにある個人のディレクトリ名（/~名前）は /~user に置き換える（r3。行は残す）。
- NASA の URL はパス部分だけを残す（? 以降のクエリ文字列は検索語などを含むため削除し、query_removed=yes を記録）。
  リクエスト行の 3 つ目より後ろ（メールアドレス等が混入している行がある）は使わない。
- 乱数は使わない（同じ入力・salt からは同じ出力）。--check で既存ファイルとの一致を確認できる。

使い方（c1-web-attack-detection ディレクトリで）:
    python3 scripts/preprocess_c1_real.py --raw-dir <原本の場所> --salt-file <salt> --private-dir <教員用の出力先>
    python3 scripts/preprocess_c1_real.py ... --check
"""

import argparse
import csv
import gzip
import hashlib
import hmac
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preprocess_common import DATA_DIR, check_or_write, to_csv_text  # noqa: E402

CTU_FILE = "ctu13/scenario11_botnet52/capture20110818-2.binetflow"
CTU_SHA256 = "cee542d4b5efe4fa1cd59b87ece5aaea9a13d8f0abe56cd07cee31590736428c"
NASA_FILE = "nasa_http/NASA_access_log_Jul95.gz"
NASA_SHA256 = "199109ed0f273e095da6ccd5fc9dc4cd8bb58daa06d62135e62090fea9d27488"

CAPTURE_ID = "CTU-13-S11"
SAMPLE_SEED = "c1-real-2026"           # 公開の seed（Background だけのホストの選択に使う）
CTU_SMALL = ("2011/08/18 15:47:00", "2011/08/18 15:54:15", 0.035)   # 窓の始まり・終わり（終わりは含まない）・選ぶ割合
CTU_EXTENDED = (None, None, 0.12)
CTU_WINDOW = ("2011/08/18 15:52:00", "2011/08/18 15:55:00")         # Traffic Dataset：全フロー（間引かない）
NASA_SMALL = ("1995-07-13T09:30:00", "1995-07-13T09:50:00")
NASA_EXTENDED = ("1995-07-13T06:00:00", "1995-07-13T10:00:00")

FLOW_COLUMNS = ["record_id", "timestamp", "src_ip", "dst_ip", "src_port", "dst_port", "protocol",
                "packet_count", "byte_count", "src_bytes", "duration", "label", "ctu_label", "capture_id",
                "source_line"]
TRANSFER_COLUMNS = ["record_id", "timestamp", "src_host", "dst_host", "byte_count", "label", "ctu_label",
                    "capture_id", "source_line"]
WEB_COLUMNS = ["request_id", "source_line", "timestamp", "method", "url", "query_removed", "status",
               "response_bytes", "label"]
NASA_LINE = re.compile(r'^(\S+) \S+ \S+ \[(\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2}) (-0400)\] "(.*)" (\d{3}) (\d+|-)$')
METHODS = ("GET", "HEAD", "POST")
USER_DIR = re.compile(r"/~[^/]*")   # Web サーバー上の個人ページ（/~名前/）。名前は個人の情報なので残さない


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def require_raw(raw_dir, rel, expected):
    path = raw_dir / rel
    if not path.exists():
        raise SystemExit(f"原データがありません: {rel}（scripts/download_real_data.py で取得する）")
    actual = sha256_file(path)
    if actual != expected:
        raise SystemExit(f"原データの SHA-256 が記録と違います: {rel}\n  記録 {expected}\n  実際 {actual}")
    return path


def unit_value(seed, value):
    """seed と値から決まる 0 以上 1 未満の数（乱数は使わない）"""
    return int(hashlib.sha256(f"{seed}:{value}".encode()).hexdigest()[:12], 16) / 16 ** 12


def assign_ids(values, salt, prefix, width=5):
    """values に salt 付きの HMAC の順位で ID を付ける。戻り値：{元の値: ID}"""
    ranked = sorted(values, key=lambda v: hmac.new(salt, v.encode("utf-8"), "sha256").hexdigest())
    return {v: f"{prefix}-{i:0{width}d}" for i, v in enumerate(ranked, start=1)}


# ----------------------------------------------------------------------
# CTU-13
# ----------------------------------------------------------------------
def ctu_label(raw_label):
    """原典のラベル（flow=From-Botnet-... など）→ benign / botnet / unknown（変更はしない。3 つに分類するだけ）"""
    if "Botnet" in raw_label:
        return "botnet"
    if "Normal" in raw_label:
        return "benign"
    if "Background" in raw_label:
        return "unknown"
    raise ValueError(f"想定外のラベル: {raw_label}")


def port(proto, value):
    if proto in ("tcp", "udp") and value.isdigit():
        return int(value)
    return -1


def ctu_timestamp(value):
    return datetime.strptime(value, "%Y/%m/%d %H:%M:%S.%f").isoformat(timespec="microseconds")


def read_ctu(path):
    rows = []
    with open(path, encoding="ascii", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            row["_line"] = line_no
            rows.append(row)
    return rows


def select_ctu(rows, start, end, fraction):
    window = [r for r in rows if (start is None or r["StartTime"] >= start) and (end is None or r["StartTime"] < end)]
    labelled_src = {r["SrcAddr"] for r in window if ctu_label(r["Label"]) != "unknown"}
    chosen = []
    for r in window:
        if r["SrcAddr"] in labelled_src or unit_value(SAMPLE_SEED, r["SrcAddr"]) < fraction:
            chosen.append(r)
    stats = {"window_flows": len(window), "window_sources": len({r["SrcAddr"] for r in window}),
             "kept_flows": len(chosen), "kept_sources": len({r["SrcAddr"] for r in chosen}),
             "labelled_sources_always_kept": len(labelled_src),
             "window_label_counts": dict(Counter(ctu_label(r["Label"]) for r in window)),
             "kept_label_counts": dict(Counter(ctu_label(r["Label"]) for r in chosen)),
             "background_source_fraction": fraction}
    return chosen, stats


def ctu_records(chosen, ids):
    flows, transfers = [], []
    for i, r in enumerate(chosen, start=1):
        proto = r["Proto"]
        common = {"timestamp": ctu_timestamp(r["StartTime"]), "label": ctu_label(r["Label"]),
                  "ctu_label": r["Label"].removeprefix("flow="), "capture_id": CAPTURE_ID,
                  "source_line": r["_line"]}
        flows.append({"record_id": i, "src_ip": ids[r["SrcAddr"]], "dst_ip": ids[r["DstAddr"]],
                      "src_port": port(proto, r["Sport"]), "dst_port": port(proto, r["Dport"]),
                      "protocol": proto.upper(), "packet_count": int(r["TotPkts"]), "byte_count": int(r["TotBytes"]),
                      "src_bytes": int(r["SrcBytes"]), "duration": f"{float(r['Dur']):.6f}", **common})
        transfers.append({"record_id": i, "src_host": ids[r["SrcAddr"]], "dst_host": ids[r["DstAddr"]],
                          "byte_count": int(r["SrcBytes"]), **common})
    return [{c: f[c] for c in FLOW_COLUMNS} for f in flows], [{c: t[c] for c in TRANSFER_COLUMNS} for t in transfers]


def build_ctu(raw_dir, salt):
    rows = read_ctu(require_raw(raw_dir, CTU_FILE, CTU_SHA256))
    for r in rows:   # 品質の確認：数値・ラベル・時刻が読めること（読めない行があれば止める）
        int(r["TotPkts"]), int(r["TotBytes"]), int(r["SrcBytes"]), float(r["Dur"]), ctu_label(r["Label"])
        ctu_timestamp(r["StartTime"])
        if int(r["SrcBytes"]) > int(r["TotBytes"]):
            raise SystemExit(f"SrcBytes > TotBytes（{r['_line']} 行目）")
    rows.sort(key=lambda r: (r["StartTime"], r["_line"]))
    small, s_stats = select_ctu(rows, *CTU_SMALL)
    ext, e_stats = select_ctu(rows, *CTU_EXTENDED)
    if not {r["_line"] for r in small} <= {r["_line"] for r in ext}:
        raise SystemExit("Real-Small が Real-Extended に含まれていません")
    ids = assign_ids({a for r in ext for a in (r["SrcAddr"], r["DstAddr"])}, salt, "host")
    small_flows, small_transfers = ctu_records(small, ids)
    ext_flows, _ = ctu_records(ext, ids)
    win_start, win_end = CTU_WINDOW
    window = [r for r in rows if win_start <= r["StartTime"] < win_end]
    win_ids = assign_ids({a for r in window for a in (r["SrcAddr"], r["DstAddr"])}, salt, "node")
    win_flows, _ = ctu_records(window, win_ids)
    w_stats = {"window": CTU_WINDOW, "flows": len(window), "sources": len({r["SrcAddr"] for r in window}),
               "addresses": len(win_ids), "label_counts": dict(Counter(ctu_label(r["Label"]) for r in window)),
               "sampling": "なし（窓の中の全フロー）"}
    original = {"flows": len(rows), "label_counts": dict(Counter(ctu_label(r["Label"]) for r in rows)),
                "sources": len({r["SrcAddr"] for r in rows}),
                "time_range": [rows[0]["StartTime"], rows[-1]["StartTime"]],
                "icmp_or_portless_flows": sum(1 for r in rows if port(r["Proto"], r["Dport"]) == -1),
                "exact_duplicate_rows": len(rows) - len({tuple(v for k, v in r.items() if k != "_line") for r in rows})}
    report = {"source_file": CTU_FILE, "source_sha256": CTU_SHA256, "original": original,
              "small": {"window": CTU_SMALL[:2], **s_stats}, "extended": {"window": "全時間", **e_stats},
              "traffic_window": w_stats,
              "excluded_rows": 0, "sample_seed": SAMPLE_SEED}
    outputs = {DATA_DIR / "c1a/network_flows_small.csv": to_csv_text(FLOW_COLUMNS, small_flows),
               DATA_DIR / "c1a/network_flows_extended.csv": to_csv_text(FLOW_COLUMNS, ext_flows),
               DATA_DIR / "c1a/network_flows_window.csv": to_csv_text(FLOW_COLUMNS, win_flows),
               DATA_DIR / "c1e/data_transfer_small.csv": to_csv_text(TRANSFER_COLUMNS, small_transfers)}
    mapping = [{"dataset": "ctu13", "anonymized": v, "original": k} for k, v in sorted(ids.items(), key=lambda x: x[1])]
    mapping += [{"dataset": "ctu13_window", "anonymized": v, "original": k}
                for k, v in sorted(win_ids.items(), key=lambda x: x[1])]
    return outputs, report, mapping


# ----------------------------------------------------------------------
# NASA-HTTP
# ----------------------------------------------------------------------
def build_nasa(raw_dir, salt):
    path = require_raw(raw_dir, NASA_FILE, NASA_SHA256)
    start, end = NASA_EXTENDED
    kept, excluded = [], Counter()
    with gzip.open(path, "rt", encoding="latin-1", newline="\n") as f:
        for line_no, line in enumerate(f, start=1):
            if "[13/Jul/1995:0" not in line:
                continue
            m = NASA_LINE.match(line.rstrip("\n"))
            if not m:
                excluded["形式が読めない行"] += 1
                continue
            host, ts, tz, request, status, size = m.groups()
            stamp = datetime.strptime(ts, "%d/%b/%Y:%H:%M:%S").isoformat()
            if not (start <= stamp < end):
                continue
            parts = request.split(" ")
            if len(parts) < 2 or parts[0] not in METHODS:
                excluded["メソッドが GET・HEAD・POST でない／URL がない"] += 1
                continue
            url = parts[1]
            if not url.startswith("/") or any(ord(ch) < 33 or ord(ch) > 126 for ch in url):
                excluded["URL が / で始まらない・制御文字や ASCII 以外を含む"] += 1
                continue
            path_part, sep, _query = url.partition("?")
            redacted = USER_DIR.sub("/~user", path_part)
            if redacted != path_part:
                excluded["（参考）個人のディレクトリ名を /~user に置き換えた行"] += 1
                path_part = redacted
            kept.append({"line": line_no, "timestamp": stamp + "-04:00", "host": host, "method": parts[0],
                         "url": path_part, "query_removed": "yes" if sep else "no", "status": int(status),
                         "response_bytes": "" if size == "-" else int(size)})
    kept.sort(key=lambda r: (r["timestamp"], r["line"]))
    n_clients = len({r["host"] for r in kept})   # 接続元は出力しない（件数だけを記録する）

    def rows(sel):
        return [{"request_id": i, "source_line": r["line"], "timestamp": r["timestamp"],
                 "method": r["method"], "url": r["url"], "query_removed": r["query_removed"], "status": r["status"],
                 "response_bytes": r["response_bytes"], "label": "unknown"} for i, r in enumerate(sel, start=1)]

    small = [r for r in kept if NASA_SMALL[0] <= r["timestamp"][:19] < NASA_SMALL[1]]
    report = {"source_file": NASA_FILE, "source_sha256": NASA_SHA256,
              "small": {"window": NASA_SMALL, "rows": len(small), "clients": len({r["host"] for r in small}),
                        "query_removed": sum(r["query_removed"] == "yes" for r in small)},
              "extended": {"window": NASA_EXTENDED, "rows": len(kept), "clients": n_clients,
                           "query_removed": sum(r["query_removed"] == "yes" for r in kept)},
              "excluded_in_extended_window_or_unparsed_on_jul13_00_09h": dict(excluded),
              "timezone": "-04:00（原典の記載どおり）",
              "client_column": "出力しない（提供者の求め：一般的な通信の傾向より詳しい分析をしない）"}
    outputs = {DATA_DIR / "c1c/web_access_log_small.csv": to_csv_text(WEB_COLUMNS, rows(small)),
               DATA_DIR / "c1c/web_access_log_extended.csv": to_csv_text(WEB_COLUMNS, rows(kept))}
    return outputs, report, []


def main(argv=None):
    ap = argparse.ArgumentParser(description="C-1 リアルデータ発展演習の前処理（教員用）")
    ap.add_argument("--raw-dir", required=True, help="原本の場所（Git 管理外）")
    ap.add_argument("--salt-file", required=True, help="匿名化の salt（教員の非公開領域。配布しない）")
    ap.add_argument("--private-dir", help="対応表・報告の出力先（教員の非公開領域）。--check のときは不要")
    ap.add_argument("--check", action="store_true", help="既存の CSV が再生成結果と一致するかだけを確認する")
    a = ap.parse_args(argv)
    salt = Path(a.salt_file).read_text(encoding="ascii").strip().encode("ascii")
    if len(salt) < 32:
        raise SystemExit("salt が短すぎます")
    raw = Path(a.raw_dir)
    outputs, report, mapping = {}, {}, []
    for name, builder in (("ctu13", build_ctu), ("nasa_http", build_nasa)):
        out, rep, mp = builder(raw, salt)
        outputs.update(out)
        report[name] = rep
        mapping += mp
    report["outputs"] = {str(p.relative_to(DATA_DIR)): hashlib.sha256(t.encode("utf-8")).hexdigest()
                         for p, t in outputs.items()}
    mismatched = check_or_write(outputs, a.check)
    if a.check:
        if mismatched:
            print("再生成結果と一致しません:", mismatched)
            return 1
        print(f"一致：{len(outputs)} ファイルは再生成結果と同じです。")
        return 0
    if not a.private_dir:
        raise SystemExit("--private-dir が必要です")
    private = Path(a.private_dir)
    private.mkdir(parents=True, exist_ok=True)
    for ds in ("ctu13", "ctu13_window"):
        (private / f"anonymization_map_{ds}.csv").write_text(
            to_csv_text(["dataset", "anonymized", "original"], [m for m in mapping if m["dataset"] == ds]),
            encoding="utf-8")
    (private / "preprocess_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                                                    encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("small", "extended")} for k, v in report.items()
                      if k != "outputs"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
