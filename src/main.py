"""AI Intelligence Hub - CLI 入口"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from rich.console import Console
from rich.table import Table

from src.analyzers.model_tracker import ModelTracker
from src.analyzers.tool_comparator import ToolComparator
from src.architecture.domain_registry import DomainRegistry
from src.architecture.roadmap_tracker import RoadmapTracker
from src.collectors.rss_collector import RSSCollector
from src.config_loader import ensure_data_dirs
from src.governance.report_governance import ReportGovernance
from src.reports.daily_report import DailyReportGenerator
from src.reports.enterprise_report import EnterpriseReportGenerator
from src.reports.weekly_report import WeeklyReportGenerator
from src.storage.database import Storage

console = Console()


def cmd_collect(_args: argparse.Namespace) -> None:
    console.print("[bold blue]📡 开始采集情报...[/]")
    collector = RSSCollector()
    items = collector.collect_all()
    storage = Storage()
    path = storage.save_raw_items(items)
    console.print(f"[green]✅ 采集完成: {len(items)} 条 → {path}[/]")


def cmd_daily(_args: argparse.Namespace) -> None:
    console.print("[bold blue]📰 生成日报...[/]")
    if _args.no_collect is False:
        cmd_collect(_args)
    generator = DailyReportGenerator()
    path = generator.run_and_save()
    console.print(f"[green]✅ 日报已生成: {path}[/]")
    content = generator.generate()
    console.print(content[:2000])
    if len(content) > 2000:
        console.print(f"\n[dim]... 完整报告见 {path}[/]")


def cmd_weekly(_args: argparse.Namespace) -> None:
    console.print("[bold blue]📊 生成周报...[/]")
    generator = WeeklyReportGenerator()
    path = generator.run_and_save()
    console.print(f"[green]✅ 周报已生成: {path}[/]")


def cmd_enterprise_report(_args: argparse.Namespace) -> None:
    console.print("[bold blue]🏢 生成企业级治理报告...[/]")
    generator = EnterpriseReportGenerator()
    path = generator.run_and_save()
    console.print(f"[green]✅ 企业级治理报告已生成: {path}[/]")


def cmd_boundary_check(_args: argparse.Namespace) -> None:
    registry = DomainRegistry()
    violations = registry.validate_cross_domain_access()
    if not violations:
        console.print("[green]✅ 域边界校验通过，无冲突边[/]")
        return
    console.print(f"[red]❌ 发现 {len(violations)} 个域边界冲突[/]")
    for issue in violations:
        console.print(f"  - {issue.from_domain} -> {issue.to_domain}: {issue.reason}")


def cmd_architecture(_args: argparse.Namespace) -> None:
    registry = DomainRegistry()
    summary = registry.architecture_summary()
    console.print("[bold]企业架构概览[/]\n")
    console.print(f"  名称: {summary['name']}")
    console.print(f"  策略: {summary['strategy']}")
    console.print(f"  规模: {summary['scale_target']}")
    console.print(f"  原则: {', '.join(summary['principles'])}")
    console.print(f"  路线图阶段: {summary['roadmap_phases']}")


def cmd_roadmap(_args: argparse.Namespace) -> None:
    tracker = RoadmapTracker()
    roadmap = tracker.roadmap
    console.print("[bold]企业实施路线图[/]\n")
    for phase in roadmap:
        console.print(f"- {phase.get('phase')} ({phase.get('timeline')})")
        for goal in phase.get("goals", []):
            console.print(f"    目标: {goal}")
        for acceptance in phase.get("acceptance", []):
            console.print(f"    验收: {acceptance}")
    summary = tracker.milestone_summary()
    console.print(
        f"\n高风险项: {summary['high_risk_count']} | 验收项总数: {summary['acceptance_count']}"
    )


def cmd_governance(_args: argparse.Namespace) -> None:
    governance = ReportGovernance()
    report_type = _args.type
    risk = _args.risk
    decision = governance.resolve(report_type, risk)
    console.print(f"[bold]报告治理策略 ({report_type})[/]\n")
    console.print(f"  模板版本: {decision.template_version}")
    console.print(f"  需审批: {'是' if decision.approval_required else '否'}")
    console.print(f"  审批角色: {decision.approver_role}")
    console.print(f"  分发渠道: {', '.join(decision.distribution_channels)}")
    console.print(f"  保留周期: {decision.retention_days} 天")


def cmd_models(_args: argparse.Namespace) -> None:
    tracker = ModelTracker()
    models = tracker.list_models(_args.region)

    table = Table(title="AI 模型注册表")
    table.add_column("ID", style="cyan")
    table.add_column("厂商")
    table.add_column("最新版本", style="green")
    table.add_column("区域")
    table.add_column("编程评分", justify="right")

    for m in models:
        latest_info = next(
            (v for v in m.get("versions", []) if v["version"] == m.get("latest_version")),
            m.get("versions", [{}])[0],
        )
        region = "🇨🇳" if m.get("region") == "domestic" else "🌍"
        table.add_row(
            m["id"],
            m["vendor"],
            m.get("latest_version", ""),
            region,
            str(latest_info.get("coding_score", "-")),
        )
    console.print(table)


def cmd_tools(_args: argparse.Namespace) -> None:
    comparator = ToolComparator()
    tools = comparator.rank_tools(_args.region)

    table = Table(title="AI 编程工具对比")
    table.add_column("工具", style="cyan")
    table.add_column("厂商")
    table.add_column("类型")
    table.add_column("区域")
    table.add_column("综合分", justify="right", style="bold green")

    for t in tools:
        region = "🇨🇳" if t.get("region") == "domestic" else "🌍"
        table.add_row(
            t["name"],
            t.get("vendor", ""),
            t.get("type", ""),
            region,
            str(t["weighted_score"]),
        )
    console.print(table)

    if _args.detail:
        console.print("\n")
        console.print(comparator.format_detailed_comparison(
            [t["id"] for t in tools[:5]]
        ))


def cmd_compare(_args: argparse.Namespace) -> None:
    comparator = ToolComparator()
    result = comparator.compare_international_vs_domestic()

    console.print("[bold]🌍 国际 Top 3[/]")
    for t in result["international_top3"]:
        console.print(f"  {t['name']}: {t['weighted_score']} 分")
    console.print("\n[bold]🇨🇳 国内 Top 3[/]")
    for t in result["domestic_top3"]:
        console.print(f"  {t['name']}: {t['weighted_score']} 分")
    console.print(f"\n{result['recommendation']}")


def cmd_add_tool(args: argparse.Namespace) -> None:
    if not args.file:
        console.print("[red]请提供 JSON 文件: --file tool.json[/]")
        sys.exit(1)
    with open(args.file, encoding="utf-8") as f:
        tool = json.load(f)
    comparator = ToolComparator()
    comparator.add_tool(tool)
    console.print(f"[green]✅ 工具已添加: {tool.get('name', tool.get('id'))}[/]")


def cmd_add_model(args: argparse.Namespace) -> None:
    if not args.file:
        console.print("[red]请提供 JSON 文件: --file model.json[/]")
        sys.exit(1)
    with open(args.file, encoding="utf-8") as f:
        model = json.load(f)
    tracker = ModelTracker()
    tracker.add_model(model)
    console.print(f"[green]✅ 模型已添加: {model.get('id')}[/]")


def cmd_status(_args: argparse.Namespace) -> None:
    storage = Storage()
    items = storage.get_raw_items(days=7)
    tracker = ModelTracker()
    comparator = ToolComparator()

    console.print("[bold]AI Intelligence Hub 状态[/]\n")
    console.print(f"  追踪模型: {len(tracker.list_models())} 个")
    console.print(f"  追踪工具: {len(comparator.list_tools())} 个")
    console.print(f"  近 7 天情报: {len(items)} 条")
    console.print(f"  国内模型: {len(tracker.list_models('domestic'))} 个")
    console.print(f"  国内工具: {len(comparator.list_tools('domestic'))} 个")
    console.print(f"  国际工具: {len(comparator.list_tools('international'))} 个")


def main() -> None:
    ensure_data_dirs()

    parser = argparse.ArgumentParser(
        description="AI Intelligence Hub - AI 情报分析系统",
    )
    sub = parser.add_subparsers(dest="command")

    p_collect = sub.add_parser("collect", help="采集 RSS 情报")
    p_collect.set_defaults(func=cmd_collect)

    p_daily = sub.add_parser("daily", help="生成日报（含采集）")
    p_daily.add_argument("--no-collect", action="store_true", help="跳过采集，使用已有数据")
    p_daily.set_defaults(func=cmd_daily)

    p_weekly = sub.add_parser("weekly", help="生成周报")
    p_weekly.set_defaults(func=cmd_weekly)

    p_enterprise = sub.add_parser("enterprise-report", help="生成企业级治理报告")
    p_enterprise.set_defaults(func=cmd_enterprise_report)

    p_boundary = sub.add_parser("boundary-check", help="校验域边界与数据边界")
    p_boundary.set_defaults(func=cmd_boundary_check)

    p_architecture = sub.add_parser("architecture", help="查看企业架构摘要")
    p_architecture.set_defaults(func=cmd_architecture)

    p_roadmap = sub.add_parser("roadmap", help="查看四阶段实施路线图")
    p_roadmap.set_defaults(func=cmd_roadmap)

    p_governance = sub.add_parser("governance", help="查看报告治理策略")
    p_governance.add_argument("--type", choices=["daily", "weekly"], default="weekly")
    p_governance.add_argument("--risk", choices=["normal", "high"], default="normal")
    p_governance.set_defaults(func=cmd_governance)

    p_models = sub.add_parser("models", help="查看模型列表")
    p_models.add_argument("--region", choices=["domestic", "international"])
    p_models.set_defaults(func=cmd_models)

    p_tools = sub.add_parser("tools", help="查看编程工具对比")
    p_tools.add_argument("--region", choices=["domestic", "international"])
    p_tools.add_argument("--detail", action="store_true", help="显示详细对比")
    p_tools.set_defaults(func=cmd_tools)

    p_compare = sub.add_parser("compare", help="国际国内工具对比")
    p_compare.set_defaults(func=cmd_compare)

    p_add_tool = sub.add_parser("add-tool", help="添加新编程工具")
    p_add_tool.add_argument("--file", required=True, help="工具 JSON 配置文件")
    p_add_tool.set_defaults(func=cmd_add_tool)

    p_add_model = sub.add_parser("add-model", help="添加新模型")
    p_add_model.add_argument("--file", required=True, help="模型 JSON 配置文件")
    p_add_model.set_defaults(func=cmd_add_model)

    p_status = sub.add_parser("status", help="系统状态")
    p_status.set_defaults(func=cmd_status)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    if hasattr(args, "no_collect"):
        args.no_collect = getattr(args, "no_collect", False)

    args.func(args)


if __name__ == "__main__":
    main()
