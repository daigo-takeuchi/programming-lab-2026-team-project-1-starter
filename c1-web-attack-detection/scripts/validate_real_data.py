"""リアルデータ（v1.2 候補）の検証と manifest の作成（教員用）

検証すること（1 つでも違えば失敗。終了コード 1）:
- 列名・列の順番、行数、record_id / request_id の連番、整数・小数として読めること、NaN・Infinity がないこと
- ラベルの値（benign / botnet / unknown）、ポート（0〜65535、ポートのない通信は -1）、プロトコルの大文字
- 時刻が ISO 8601 として読め、昇順であること。CTU-13 はタイムゾーンなし、NASA は -04:00
- 匿名 ID の形（Evaluation Dataset は host-00001、Traffic Dataset は node-00001。混在しないこと）。IPv4 アドレス・メールアドレス・ドメイン名らしい文字列が残っていないこと
- NASA に接続元の列がないこと（列名で確認）。URL に個人のディレクトリ名（/~名前。/~user 以外）がないこと。NASA の URL が / で始まり、? 以降（クエリ文字列）・空白・制御文字を含まないこと
- Real-Small が Real-Extended に含まれること（source_line で照合し、同じ行は同じ内容）
- data_transfer_small.csv が network_flows_small.csv と同じフローであること（byte_count = src_bytes）
- 完全に同じ行（record_id 以外）の重複がないこと
- data/real_data_manifest.json の SHA-256・行数・列数・ラベル別件数と一致すること

使い方（c1-web-attack-detection ディレクトリで）:
    python3 scripts/validate_real_data.py                    # 検証
    python3 scripts/validate_real_data.py --write-manifest   # 検証して manifest を作り直す（教員がデータを更新したとき）
    python3 scripts/validate_real_data.py --data-dir <別の data>  # テスト用（壊したコピーの検証など）
"""

import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
MANIFEST_NAME = "real_data_manifest.json"

FLOW_COLUMNS = ["record_id", "timestamp", "src_ip", "dst_ip", "src_port", "dst_port", "protocol",
                "packet_count", "byte_count", "src_bytes", "duration", "label", "ctu_label", "capture_id",
                "source_line"]
TRANSFER_COLUMNS = ["record_id", "timestamp", "src_host", "dst_host", "byte_count", "label", "ctu_label",
                    "capture_id", "source_line"]
WEB_COLUMNS = ["request_id", "source_line", "timestamp", "method", "url", "query_removed", "status",
               "response_bytes", "label"]

CTU = {"dataset": "CTU-13 Scenario 11 (CTU-Malware-Capture-Botnet-52)",
       "provider": "Stratosphere Laboratory, Czech Technical University in Prague (CTU)",
       "source_url": "https://mcfp.felk.cvut.cz/publicDatasets/CTU-Malware-Capture-Botnet-52/detailed-bidirectional-flow-labels/capture20110818-2.binetflow",
       "dataset_page": "https://www.stratosphereips.org/datasets-ctu13",
       "license": "CC BY（Stratosphere Laboratory の datasets-overview に \"published with the license Creative Commons CC-BY\"）",
       "citation": "Sebastian Garcia, Martin Grill, Jan Stiborek, Alejandro Zunino. An empirical comparison of botnet detection methods. Computers and Security 45 (2014) 100-123. https://doi.org/10.1016/j.cose.2014.05.011",
       "raw_sha256": "cee542d4b5efe4fa1cd59b87ece5aaea9a13d8f0abe56cd07cee31590736428c", "raw_bytes": 14596615,
       "retrieved": "2026-12-04",
       "observation": "CTU の大学ネットワークの実際の通信（Background）に、管理された環境で感染させた端末（RBot）の通信を加えて、大学のルーターで記録したもの。Argus の双方向フロー。分類 C（実環境の通信＋人工的に発生させた攻撃）",
       "label_method": "原典の Label 列（提供者が付与）。Botnet = 感染端末の IP からのフロー、Normal = 提供者が確認した正常な端末のフィルターに合うフロー、Background = それ以外（未確認）。benign / botnet / unknown に分類しただけで、値は変えていない",
       "original_label_counts": {"benign": 2718, "botnet": 8164, "unknown": 96369, "flows": 107251,
                                 "unknown_ratio": "89.9%"},
       "preprocess_script": "scripts/preprocess_c1_real.py", "sample_seed": "c1-real-2026"}
NASA = {"dataset": "NASA-HTTP (NASA Kennedy Space Center WWW server, July 1995)",
        "provider": "Internet Traffic Archive（ログの収集：Jim Dumoulin / KSC、提供：Martin Arlitt・Carey Williamson / University of Saskatchewan）",
        "source_url": "https://ita.ee.lbl.gov/traces/NASA_access_log_Jul95.gz",
        "dataset_page": "https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html",
        "license": "\"The traces may be freely redistributed.\"（公式ページの Restrictions）。\"Please do not however attempt any analysis beyond general traffic patterns.\"（同ページの Privacy）。アーカイブ全体の条件：\"Archive users agree to not perform traffic analysis aimed at circumventing the degree of privacy present in a trace.\"（https://ita.ee.lbl.gov/index.html）。確認日 2026-12-04",
        "privacy_handling": "接続元（ホスト名・IP アドレス）の列は配布しない。URL はパスのみ（クエリ削除）、個人のディレクトリ名（/~名前）は /~user に置換。個別 URL への規則の適用は全体の傾向を数えるための中間処理に限り、結果は件数（時間帯別・規則別・種類別）で扱う。規則に当てはまる件数を攻撃の件数とみなさない",
        "citation": "M. Arlitt, C. Williamson. Web Server Workload Characterization: The Search for Invariants. ACM SIGMETRICS 1996.",
        "raw_sha256": "199109ed0f273e095da6ccd5fc9dc4cd8bb58daa06d62135e62090fea9d27488", "raw_bytes": 20676672,
        "retrieved": "2026-12-04",
        "observation": "実際に運用されていた Web サーバーのアクセスログ（分類 A：実環境）。攻撃のラベルはない",
        "label_method": "ラベルなし（label はすべて unknown）。攻撃がないこと・すべて正常であることは確認されていない",
        "preprocess_script": "scripts/preprocess_c1_real.py", "sample_seed": None}

FILES = {
    "c1a/network_flows_small.csv": ("flow", CTU, "Evaluation Dataset（Real-Small）：2011-08-18 15:47:00〜15:54:15。送信元ホスト単位の抽出（Background だけのホストは 3.5%）"),
    "c1a/network_flows_extended.csv": ("flow", CTU, "Evaluation Dataset（Real-Extended）：記録の全時間（15:39:35〜15:55:46）。送信元ホスト単位の抽出（Background だけのホストは 12%）"),
    "c1a/network_flows_window.csv": ("window", CTU, "Traffic Dataset：2011-08-18 15:52:00〜15:55:00 の全フロー（間引きなし、unknown を含む）。匿名 ID は node-#####（Evaluation Dataset の host-##### とは対応しない）"),
    "c1e/data_transfer_small.csv": ("transfer", CTU, "network_flows_small.csv と同じフロー。byte_count = 原典の SrcBytes"),
    "c1c/web_access_log_small.csv": ("web", NASA, "Real-Small：1995-07-13 09:30:00〜09:50:00（-04:00）の全リクエスト"),
    "c1c/web_access_log_extended.csv": ("web", NASA, "Real-Extended：1995-07-13 06:00:00〜10:00:00（-04:00）の全リクエスト"),
}
COLUMNS = {"flow": FLOW_COLUMNS, "window": FLOW_COLUMNS, "transfer": TRANSFER_COLUMNS, "web": WEB_COLUMNS}
INT_COLUMNS = {"flow": ["record_id", "src_port", "dst_port", "packet_count", "byte_count", "src_bytes", "source_line"],
               "window": ["record_id", "src_port", "dst_port", "packet_count", "byte_count", "src_bytes", "source_line"],
               "transfer": ["record_id", "byte_count", "source_line"],
               "web": ["request_id", "source_line", "status"]}
LABELS = {"flow": {"benign", "botnet", "unknown"}, "window": {"benign", "botnet", "unknown"}, "transfer": {"benign", "botnet", "unknown"}, "web": {"unknown"}}
HOST_ID = re.compile(r"^host-\d{5}$")
NODE_ID = re.compile(r"^node-\d{5}$")
WINDOW_RANGE = ("2011-08-18T15:52:00", "2011-08-18T15:55:00")
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
DOMAIN = re.compile(r"\b(?:[a-z0-9-]+\.)+(?:com|net|org|edu|gov|mil|jp|uk|de|ca|au|cz)\b", re.IGNORECASE)
PROTOCOLS = {"TCP", "UDP", "ICMP", "IGMP", "RTCP", "ARP", "RTP", "IPV6-ICMP", "UDT", "RARP", "IPX/SPX", "IPV6", "PIM"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    data = path.read_bytes()
    text = data.decode("utf-8")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    return data, rows[0], [dict(zip(rows[0], r)) | {"_n": len(r)} for r in rows[1:]]


def check_file(rel, kind, rows, header, errors):
    def err(msg):
        if len(errors) < 50:
            errors.append(f"{rel}: {msg}")

    if header != COLUMNS[kind]:
        err(f"列名が違います: {header}")
        return
    id_col = "request_id" if kind == "web" else "record_id"
    prev_time, seen = None, set()
    for i, r in enumerate(rows, start=1):
        where = f"{i} 行目"
        if r["_n"] != len(header):
            err(f"{where}: 列の数が違います")
            continue
        for c in INT_COLUMNS[kind]:
            try:
                r[c] = int(r[c])
            except ValueError:
                err(f"{where}: {c} が整数ではありません（{r[c]!r}）")
        if r[id_col] != i:
            err(f"{where}: {id_col} が連番ではありません")
        if r["label"] not in LABELS[kind]:
            err(f"{where}: label の値が想定外です（{r['label']!r}）")
        try:
            t = datetime.fromisoformat(r["timestamp"])
        except ValueError:
            err(f"{where}: timestamp が読めません（{r['timestamp']!r}）")
            continue
        if kind == "web" and (t.utcoffset() is None or t.utcoffset().total_seconds() != -4 * 3600):
            err(f"{where}: タイムゾーンが -04:00 ではありません")
        if kind != "web" and t.tzinfo is not None:
            err(f"{where}: CTU-13 の時刻にタイムゾーンが付いています（原典に記載がない）")
        if prev_time is not None and t < prev_time:
            err(f"{where}: 時刻が昇順ではありません")
        prev_time = t
        key = tuple(v for k, v in r.items() if k not in (id_col, "_n"))
        if key in seen:
            err(f"{where}: 重複した行があります")
        seen.add(key)
        if kind in ("flow", "window"):
            id_pattern = NODE_ID if kind == "window" else HOST_ID
            for c in ("src_ip", "dst_ip"):
                if not id_pattern.match(r[c]):
                    err(f"{where}: {c} が匿名 ID の形ではありません")
            if kind == "window" and not (WINDOW_RANGE[0] <= r["timestamp"] < WINDOW_RANGE[1]):
                err(f"{where}: Traffic Dataset の時間窓の外の時刻です")
            if r["protocol"] not in PROTOCOLS:
                err(f"{where}: protocol が想定外です（{r['protocol']!r}）")
            for c in ("src_port", "dst_port"):
                v = r[c]
                if isinstance(v, int) and not (v == -1 or 0 <= v <= 65535):
                    err(f"{where}: {c} の範囲が不正です（{v}）")
                if isinstance(v, int) and v == -1 and r["protocol"] == "UDP":
                    err(f"{where}: UDP なのにポートが -1 です")
            try:
                d = float(r["duration"])
                if not math.isfinite(d) or d < 0:
                    err(f"{where}: duration が不正です（{r['duration']!r}）")
            except ValueError:
                err(f"{where}: duration が数ではありません（{r['duration']!r}）")
            if all(isinstance(r[c], int) for c in ("byte_count", "src_bytes", "packet_count")):
                if r["src_bytes"] > r["byte_count"] or r["byte_count"] < 0 or r["packet_count"] <= 0:
                    err(f"{where}: バイト数・パケット数の関係が不正です")
        if kind == "transfer":
            for c in ("src_host", "dst_host"):
                if not HOST_ID.match(r[c]):
                    err(f"{where}: {c} が匿名 ID の形ではありません")
            if isinstance(r["byte_count"], int) and r["byte_count"] < 0:
                err(f"{where}: byte_count が負です")
        if kind in ("flow", "window", "transfer"):
            expected = {"botnet": "Botnet", "benign": "Normal", "unknown": "Background"}.get(r["label"])
            if expected and expected not in r["ctu_label"]:
                err(f"{where}: label と ctu_label が一致しません（{r['label']} / {r['ctu_label']}）")
        if kind == "web":
            url = r["url"]
            if not url.startswith("/") or "?" in url or any(ord(ch) < 33 or ord(ch) > 126 for ch in url):
                err(f"{where}: url の形が不正です（クエリ・空白・制御文字は不可）")
            if re.search(r"/~(?!user(/|$))", url):
                err(f"{where}: url に個人のディレクトリ名（/~名前）が残っています")
            if r["method"] not in ("GET", "HEAD", "POST") or r["query_removed"] not in ("yes", "no"):
                err(f"{where}: method / query_removed の値が不正です")
            if isinstance(r["status"], int) and not 100 <= r["status"] <= 599:
                err(f"{where}: status の範囲が不正です")
            if r["response_bytes"] != "" and not r["response_bytes"].isdigit():
                err(f"{where}: response_bytes が整数でも空欄でもありません")
        text = ",".join(str(v) for k, v in r.items() if k != "_n")
        for name, pat in (("IPv4 アドレス", IPV4), ("メールアドレス", EMAIL), ("ドメイン名", DOMAIN)):
            found = pat.findall(text)
            if pat is DOMAIN:   # NASA の公開サーバー名（URL の打ち間違いで現れる）は利用者の情報ではないので許可する
                found = [d for d in found if not (kind == "web" and d.lower().endswith("nasa.gov"))]
            if found:
                err(f"{where}: {name}らしい文字列が残っています")


def validate(data_dir, write_manifest=False):
    errors, entries, loaded = [], {}, {}
    for rel, (kind, meta, note) in FILES.items():
        path = data_dir / rel
        if not path.exists():
            errors.append(f"{rel}: ファイルがありません")
            continue
        try:
            data, header, rows = read(path)
        except (UnicodeDecodeError, csv.Error, IndexError) as e:
            errors.append(f"{rel}: 読めません（{type(e).__name__}）")
            continue
        check_file(rel, kind, rows, header, errors)
        if header == COLUMNS[kind] and all(r["_n"] == len(header) for r in rows):
            loaded[rel] = rows            # 列がそろっているファイルだけを、ファイル間の照合に使う
        entries[rel] = {"dataset": meta["dataset"], "kind": kind, "note": note, "sha256": sha256(data),
                        "bytes": len(data), "rows": len(rows), "columns": len(header), "column_names": header,
                        "label_counts": dict(sorted(Counter(r["label"] for r in rows).items()))}
    # Small ⊂ Extended、Small の C-1A と C-1E は同じフロー
    for small, ext, key in (("c1a/network_flows_small.csv", "c1a/network_flows_extended.csv", "source_line"),
                            ("c1c/web_access_log_small.csv", "c1c/web_access_log_extended.csv", "source_line")):
        if small in loaded and ext in loaded:
            id_col = "request_id" if "web" in small else "record_id"
            ext_map = {r[key]: {k: v for k, v in r.items() if k != id_col} for r in loaded[ext]}
            for r in loaded[small]:
                if ext_map.get(r[key]) != {k: v for k, v in r.items() if k != id_col}:
                    errors.append(f"{small}: source_line {r[key]} が Extended にない、または内容が違います")
                    break
    fs, ts = loaded.get("c1a/network_flows_small.csv"), loaded.get("c1e/data_transfer_small.csv")
    if fs is not None and ts is not None:
        same = len(fs) == len(ts) and all(
            (f["source_line"], f["src_ip"], f["dst_ip"], f["src_bytes"], f["label"], f["timestamp"]) ==
            (t["source_line"], t["src_host"], t["dst_host"], t["byte_count"], t["label"], t["timestamp"])
            for f, t in zip(fs, ts))
        if not same:
            errors.append("c1e/data_transfer_small.csv が c1a/network_flows_small.csv と同じフローではありません")
    manifest_path = data_dir / MANIFEST_NAME
    manifest = {"name": "C-1 real data extension (v1.2 candidate)",
                "note": "scripts/validate_real_data.py --write-manifest で作成。各ファイルの出典・SHA-256・件数。",
                "sources": {"ctu13": CTU, "nasa_http": NASA}, "files": entries}
    if write_manifest and not errors:
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"作成: {manifest_path.name}")
    elif not write_manifest:
        if not manifest_path.exists():
            errors.append(f"{MANIFEST_NAME} がありません")
        else:
            stored = json.loads(manifest_path.read_text(encoding="utf-8"))
            for rel, e in entries.items():
                s = stored.get("files", {}).get(rel)
                if s is None:
                    errors.append(f"{MANIFEST_NAME} に {rel} の記録がありません")
                    continue
                for k in ("sha256", "bytes", "rows", "columns", "label_counts"):
                    if s.get(k) != e[k]:
                        errors.append(f"{rel}: {k} が {MANIFEST_NAME} と一致しません")
    return errors, entries


def main(argv=None):
    ap = argparse.ArgumentParser(description="C-1 リアルデータの検証（教員用）")
    ap.add_argument("--data-dir", default=str(PROJECT_DIR / "data"))
    ap.add_argument("--write-manifest", action="store_true")
    a = ap.parse_args(argv)
    errors, entries = validate(Path(a.data_dir), a.write_manifest)
    for rel, e in entries.items():
        print(f"{rel}: {e['rows']:,} 行 × {e['columns']} 列、{e['bytes']:,} バイト、{e['label_counts']}")
    if errors:
        print(f"[NG] {len(errors)} 件の問題:")
        for x in errors:
            print("  -", x)
        return 1
    print("[OK] すべての検証に合格しました。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
