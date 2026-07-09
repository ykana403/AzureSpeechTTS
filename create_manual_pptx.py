from __future__ import annotations

import html
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "manual"
PPTX_PATH = OUT_DIR / "AzureSpeechTTS_利用マニュアル_最新版.pptx"
LOGO_PATH = ROOT / "icon" / "AzureSpeechTTS_256.png"

EMU_W = 12192000
EMU_H = 6858000


def xml_text(text: str) -> str:
    return escape(text)


def text_box(
    shape_id: int,
    name: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    lines: list[str],
    size: int = 2400,
    bold: bool = False,
    color: str = "1F2937",
) -> str:
    paragraphs = []
    for line in lines:
        if not line:
            paragraphs.append("<a:p/>")
            continue
        paragraphs.append(
            f"""
          <a:p>
            <a:r>
              <a:rPr lang="ja-JP" sz="{size}" dirty="0"{' b="1"' if bold else ''}>
                <a:solidFill><a:srgbClr val="{color}"/></a:solidFill>
                <a:latin typeface="Meiryo"/>
                <a:ea typeface="Meiryo"/>
                <a:cs typeface="Meiryo"/>
              </a:rPr>
              <a:t>{xml_text(line)}</a:t>
            </a:r>
            <a:endParaRPr lang="ja-JP" sz="{size}">
              <a:latin typeface="Meiryo"/>
              <a:ea typeface="Meiryo"/>
            </a:endParaRPr>
          </a:p>"""
        )
    return f"""
      <p:sp>
        <p:nvSpPr>
          <p:cNvPr id="{shape_id}" name="{xml_text(name)}"/>
          <p:cNvSpPr txBox="1"/>
          <p:nvPr/>
        </p:nvSpPr>
        <p:spPr>
          <a:xfrm>
            <a:off x="{x}" y="{y}"/>
            <a:ext cx="{cx}" cy="{cy}"/>
          </a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          <a:noFill/>
        </p:spPr>
        <p:txBody>
          <a:bodyPr wrap="square" rtlCol="0">
            <a:spAutoFit/>
          </a:bodyPr>
          <a:lstStyle/>
          {''.join(paragraphs)}
        </p:txBody>
      </p:sp>"""


def rounded_rect(shape_id: int, x: int, y: int, cx: int, cy: int, fill: str, line: str = "D7DEE8") -> str:
    return f"""
      <p:sp>
        <p:nvSpPr>
          <p:cNvPr id="{shape_id}" name="Panel {shape_id}"/>
          <p:cNvSpPr/>
          <p:nvPr/>
        </p:nvSpPr>
        <p:spPr>
          <a:xfrm>
            <a:off x="{x}" y="{y}"/>
            <a:ext cx="{cx}" cy="{cy}"/>
          </a:xfrm>
          <a:prstGeom prst="roundRect"><a:avLst/></a:prstGeom>
          <a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>
          <a:ln w="9525"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>
        </p:spPr>
      </p:sp>"""


def image(shape_id: int, rel_id: str, x: int, y: int, cx: int, cy: int) -> str:
    return f"""
      <p:pic>
        <p:nvPicPr>
          <p:cNvPr id="{shape_id}" name="Application Icon"/>
          <p:cNvPicPr/>
          <p:nvPr/>
        </p:nvPicPr>
        <p:blipFill>
          <a:blip r:embed="{rel_id}"/>
          <a:stretch><a:fillRect/></a:stretch>
        </p:blipFill>
        <p:spPr>
          <a:xfrm>
            <a:off x="{x}" y="{y}"/>
            <a:ext cx="{cx}" cy="{cy}"/>
          </a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
        </p:spPr>
      </p:pic>"""


def slide_xml(title: str, bullets: list[str], subtitle: str | None = None, use_logo: bool = False) -> str:
    shapes = [
        rounded_rect(2, 365000, 280000, 11460000, 6200000, "F8FAFC", "DDE6F0"),
        text_box(3, "Title", 720000, 550000, 9500000, 620000, [title], size=3300, bold=True, color="0F172A"),
    ]
    if subtitle:
        shapes.append(text_box(4, "Subtitle", 720000, 1180000, 9200000, 480000, [subtitle], size=1700, color="475569"))
    if use_logo:
        shapes.append(image(5, "rId2", 9980000, 520000, 1100000, 1100000))

    bullet_lines = [f"・{line}" for line in bullets]
    shapes.append(text_box(6, "Body", 860000, 1760000, 10200000, 4200000, bullet_lines, size=2050, color="1F2937"))

    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:bg>
      <p:bgPr><a:solidFill><a:srgbClr val="EAF2FB"/></a:solidFill></p:bgPr>
    </p:bg>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      {''.join(shapes)}
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def rels_xml(has_image: bool) -> str:
    image_rel = (
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/AzureSpeechTTS_256.png"/>'
        if has_image
        else ""
    )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  {image_rel}
</Relationships>"""


SLIDES = [
    (
        "Azure AI Speech TTS 利用マニュアル",
        "入力した日本語テキストをAzure AI Speechで音声ファイル化するデスクトップアプリ",
        [
            "対象: Windowsでこのアプリを利用するユーザー",
            "対応形式: mp3 / wav",
            "主な用途: 文章の音声化、テキストファイルの行ごとの音声生成",
            "Azure Speechキーはユーザーごとに入力・保存できます",
        ],
        True,
    ),
    (
        "1. アプリの概要",
        None,
        [
            "Azure AI SpeechのTTS機能を使って高品質な音声ファイルを作成します",
            "テキストを直接入力する方法と、テキストファイルを読み込む方法があります",
            "1つの文章を1ファイルにする生成と、改行ごとに複数ファイルを作る生成に対応しています",
            "音声モデル、話速、ピッチ、音量、保存形式を画面上で指定できます",
        ],
        False,
    ),
    (
        "2. 起動前に準備するもの",
        None,
        [
            "Azureポータルで作成した Speech リソース",
            "Speech リソースのキー1またはキー2",
            "Speech リソースのリージョン名 例: japaneast",
            "出力先フォルダまたは保存先ファイルを作成できる権限",
        ],
        False,
    ),
    (
        "3. 初回起動と設定保存",
        None,
        [
            "AzureSpeechTTS.exeをダブルクリックして起動します",
            "Azure Speech キー欄にキー1またはキー2を入力します",
            "リージョン欄に japaneast などのリージョン名を入力します",
            "設定を保存を押すと、次回以降も同じユーザー環境で利用できます",
        ],
        False,
    ),
    (
        "4. 画面の主な項目",
        None,
        [
            "音声モデル: Nanami / Keita / Aoi / Daichi / Mayu / Naoki / Shiori から選択",
            "話速: -50% から +50% まで調整",
            "ピッチ: -20% から +20% まで調整",
            "音量: -50% から +50% まで調整",
            "保存形式: mp3 または wav を選択",
        ],
        False,
    ),
    (
        "5. テキストを直接入力する",
        None,
        [
            "テキスト入力ボタンを押すとテキストボックスが表示されます",
            "短い文章やすぐ音声化したい文章を直接入力します",
            "閉じるボタンでテキストボックスを非表示にできます",
            "入力内容は閉じても残ります",
        ],
        False,
    ),
    (
        "6. テキストファイルを読み込む",
        None,
        [
            "テキストファイル読込ボタンから .txt ファイルを選択します",
            "UTF-8 / UTF-8 BOM / Shift-JIS / CP932 の読み込みを想定しています",
            "読み込んだ内容はテキストボックスに反映されます",
            "空のテキストファイルは生成対象にできません",
        ],
        False,
    ),
    (
        "7. 1つの音声ファイルを生成する",
        None,
        [
            "テキストを入力または読み込みます",
            "保存形式を mp3 または wav から選択します",
            "保存先選択で出力ファイル名を指定します",
            "音声生成ボタンを押すと、入力テキスト全体が1つの音声ファイルになります",
        ],
        False,
    ),
    (
        "8. 改行ごとに音声ファイルを生成する",
        None,
        [
            "テキスト内の1行を1つの音声ファイルとして生成します",
            "空行は自動でスキップされます",
            "フォルダ選択で保存先フォルダを指定します",
            "行ごと音声生成ボタンを押すと、001_本文.mp3 のような連番ファイルが作成されます",
        ],
        False,
    ),
    (
        "9. エラー時の確認ポイント",
        None,
        [
            "キーが未入力の場合: Azure Speech キーを入力してください",
            "リージョンが未入力または誤りの場合: japaneast など正しい値を確認してください",
            "テキストが空の場合: 音声化する文章を入力または読み込んでください",
            "ネットワークや証明書エラーの場合: 会社PCのプロキシ・証明書設定を確認してください",
        ],
        False,
    ),
    (
        "10. 配布時の注意",
        None,
        [
            "exeだけを配布しても利用できます",
            "Azure Speechキーは配布者ではなく利用者ごとに入力する運用が安全です",
            "キーを共有する場合は利用量・課金・権限管理に注意してください",
            "商用利用時はMicrosoft Azureの利用規約と料金を確認してください",
        ],
        False,
    ),
    (
        "11. 動作確認手順",
        None,
        [
            "1. アプリを起動する",
            "2. Azure Speechキーとリージョンを入力して設定を保存する",
            "3. テキスト入力から短い文章を入力する",
            "4. 保存形式をmp3にして保存先を選択する",
            "5. 音声生成を押し、生成完了メッセージと出力ファイルを確認する",
        ],
        False,
    ),
]


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_pptx() -> None:
    temp_dir = Path(tempfile.gettempdir()) / "AzureSpeechTTS_manual_pptx_build"
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    if PPTX_PATH.exists():
        PPTX_PATH.unlink()

    (temp_dir / "_rels").mkdir(parents=True)
    (temp_dir / "docProps").mkdir()
    (temp_dir / "ppt" / "_rels").mkdir(parents=True)
    (temp_dir / "ppt" / "slides" / "_rels").mkdir(parents=True)
    (temp_dir / "ppt" / "slideLayouts" / "_rels").mkdir(parents=True)
    (temp_dir / "ppt" / "slideMasters" / "_rels").mkdir(parents=True)
    (temp_dir / "ppt" / "theme").mkdir(parents=True)
    (temp_dir / "ppt" / "media").mkdir(parents=True)

    shutil.copy2(LOGO_PATH, temp_dir / "ppt" / "media" / "AzureSpeechTTS_256.png")

    content_types = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
                     '<Default Extension="xml" ContentType="application/xml"/>',
                     '<Default Extension="png" ContentType="image/png"/>',
                     '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
                     '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
                     '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
                     '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
                     '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
                     '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>']
    for idx in range(1, len(SLIDES) + 1):
        content_types.append(f'<Override PartName="/ppt/slides/slide{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
    content_types.append("</Types>")
    write_file(temp_dir / "[Content_Types].xml", "\n".join(content_types))

    write_file(temp_dir / "_rels" / ".rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>""")

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_file(temp_dir / "docProps" / "core.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
                   xmlns:dc="http://purl.org/dc/elements/1.1/"
                   xmlns:dcterms="http://purl.org/dc/terms/"
                   xmlns:dcmitype="http://purl.org/dc/dcmitype/"
                   xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Azure AI Speech TTS 利用マニュアル</dc:title>
  <dc:creator>Codex</dc:creator>
  <cp:lastModifiedBy>Codex</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>""")

    write_file(temp_dir / "docProps" / "app.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
            xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Microsoft PowerPoint</Application>
  <PresentationFormat>ワイド画面</PresentationFormat>
  <Slides>{len(SLIDES)}</Slides>
</Properties>""")

    slide_ids = []
    pres_rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
                 '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>']
    for idx in range(1, len(SLIDES) + 1):
        rid = idx + 2
        slide_ids.append(f'<p:sldId id="{255 + idx}" r:id="rId{rid}"/>')
        pres_rels.append(f'<Relationship Id="rId{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{idx}.xml"/>')
    pres_rels.append("</Relationships>")

    write_file(temp_dir / "ppt" / "presentation.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
  <p:sldIdLst>{''.join(slide_ids)}</p:sldIdLst>
  <p:sldSz cx="{EMU_W}" cy="{EMU_H}" type="wide"/>
  <p:notesSz cx="6858000" cy="9144000"/>
  <p:defaultTextStyle/>
</p:presentation>""")
    write_file(temp_dir / "ppt" / "_rels" / "presentation.xml.rels", "\n".join(pres_rels))

    write_file(temp_dir / "ppt" / "slideMasters" / "slideMaster1.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
  <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
  <p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>
  <p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles>
</p:sldMaster>""")
    write_file(temp_dir / "ppt" / "slideMasters" / "_rels" / "slideMaster1.xml.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>""")

    write_file(temp_dir / "ppt" / "slideLayouts" / "slideLayout1.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">
  <p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sldLayout>""")
    write_file(temp_dir / "ppt" / "slideLayouts" / "_rels" / "slideLayout1.xml.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>""")

    write_file(temp_dir / "ppt" / "theme" / "theme1.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Azure Speech TTS">
  <a:themeElements>
    <a:clrScheme name="Azure"><a:dk1><a:srgbClr val="0F172A"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="1E293B"/></a:dk2><a:lt2><a:srgbClr val="EAF2FB"/></a:lt2><a:accent1><a:srgbClr val="2563EB"/></a:accent1><a:accent2><a:srgbClr val="06B6D4"/></a:accent2><a:accent3><a:srgbClr val="8B5CF6"/></a:accent3><a:accent4><a:srgbClr val="10B981"/></a:accent4><a:accent5><a:srgbClr val="F59E0B"/></a:accent5><a:accent6><a:srgbClr val="EF4444"/></a:accent6><a:hlink><a:srgbClr val="2563EB"/></a:hlink><a:folHlink><a:srgbClr val="7C3AED"/></a:folHlink></a:clrScheme>
    <a:fontScheme name="Meiryo"><a:majorFont><a:latin typeface="Meiryo"/><a:ea typeface="Meiryo"/><a:cs typeface="Meiryo"/></a:majorFont><a:minorFont><a:latin typeface="Meiryo"/><a:ea typeface="Meiryo"/><a:cs typeface="Meiryo"/></a:minorFont></a:fontScheme>
    <a:fmtScheme name="Default"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle/></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>
  </a:themeElements>
</a:theme>""")

    for idx, (title, subtitle, bullets, use_logo) in enumerate(SLIDES, start=1):
        write_file(temp_dir / "ppt" / "slides" / f"slide{idx}.xml", slide_xml(title, bullets, subtitle, use_logo))
        write_file(temp_dir / "ppt" / "slides" / "_rels" / f"slide{idx}.xml.rels", rels_xml(use_logo))

    with zipfile.ZipFile(PPTX_PATH, "w", compression=zipfile.ZIP_DEFLATED) as pptx:
        for path in sorted(temp_dir.rglob("*")):
            if path.is_file():
                pptx.write(path, path.relative_to(temp_dir).as_posix())

    shutil.rmtree(temp_dir)


if __name__ == "__main__":
    OUT_DIR.mkdir(exist_ok=True)
    build_pptx()
    print(PPTX_PATH)
