import os
from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename

from agents.document_parser_agent import DocumentParserAgent
from agents.format_check_agent import FormatCheckAgent
from agents.typo_check_agent import TypoCheckAgent
from agents.consistency_check_agent import ConsistencyCheckAgent
from agents.report_agent import ReportAgent


UPLOAD_FOLDER = "uploads"
REPORT_FOLDER = "reports"
ALLOWED_EXTENSIONS = {"docx", "pdf"}

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["REPORT_FOLDER"] = REPORT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/check", methods=["POST"])
def check_document():
    if "file" not in request.files:
        return "未检测到上传文件", 400

    file = request.files["file"]

    if file.filename == "":
        return "未选择文件", 400

    if not allowed_file(file.filename):
        return "仅支持上传 .docx 或 .pdf 文件", 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(file_path)

    parser_agent = DocumentParserAgent(file_path)
    document_data = parser_agent.parse()

    format_agent = FormatCheckAgent(document_data)
    format_issues = format_agent.check()

    typo_agent = TypoCheckAgent(document_data)
    typo_issues = typo_agent.check()

    consistency_agent = ConsistencyCheckAgent(document_data)
    consistency_issues = consistency_agent.check()

    report_agent = ReportAgent(
        filename=filename,
        document_data=document_data,
        format_issues=format_issues,
        typo_issues=typo_issues,
        consistency_issues=consistency_issues,
        report_folder=app.config["REPORT_FOLDER"]
    )

    report_path = report_agent.generate_markdown_report()

    all_issues = {
        "format_issues": format_issues,
        "typo_issues": typo_issues,
        "consistency_issues": consistency_issues
    }

    return render_template(
        "result.html",
        filename=filename,
        all_issues=all_issues,
        report_file=os.path.basename(report_path)
    )


@app.route("/download/<filename>", methods=["GET"])
def download_report(filename):
    report_path = os.path.join(app.config["REPORT_FOLDER"], filename)

    if not os.path.exists(report_path):
        return "报告文件不存在", 404

    return send_file(report_path, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
