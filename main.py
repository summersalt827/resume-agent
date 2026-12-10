"""Resume Agent - AI-powered resume assistant CLI."""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()


def _check_new_interview_docs():
    """Check if new interview docs were generated since last run, prompt cleanup."""
    from agent.interview_doc_tracker import check_for_new_docs, mark_docs_seen, prompt_cleanup_interview_docs

    new_files, state = check_for_new_docs()
    if not new_files:
        mark_docs_seen()
        return

    last_run = state.get("last_main_run", "未知")
    console.print(f"\n[yellow]📋 检测到上次运行后生成了 {len(new_files)} 份新面试文档[/yellow]")
    console.print(f"[dim]上次运行: {last_run}[/dim]")

    if Confirm.ask("是否清理旧的面试文档？", default=False):
        prompt_cleanup_interview_docs()
    else:
        mark_docs_seen()


def show_banner():
    console.print(Panel.fit(
        "[bold cyan]📄 Resume Agent[/bold cyan]\n"
        "[dim]AI 简历助手 - 生成 / 优化 / 定制 / 翻译[/dim]",
        border_style="cyan",
    ))


def show_menu():
    console.print("\n[bold]请选择功能：[/bold]\n")
    options = [
        ("1", "📝 生成简历", "从零开始，根据个人信息生成完整简历"),
        ("2", "✨ 优化简历", "分析并润色已有简历，提升专业度"),
        ("3", "📊 简历匹配打分", "根据 JD 对所有简历版本进行匹配度评估和排名"),
        ("4", "🎯 定制简历", "根据目标职位 JD 定制简历内容"),
        ("5", "🌐 翻译简历", "中英文简历互译"),
        ("6", "📂 管理项目经验", "录入/查看/删除/同步项目经验，供优化简历时参考"),
        ("7", "📮 投递与面试管理", "管理投递公司、面试记录与反馈，提取改进建议优化简历"),
        ("8", "🔍 岗位抓取", "搜索 LinkedIn / Wellfound / MyCareersFuture 岗位并加入投递池"),
        ("9", "📝 Cover Letter", "根据 JD + 简历生成定制化求职信 (MD → PDF)"),
        ("10", "📈 技能缺口分析", "对比 JD 要求与个人能力，输出技能差距与学习路线"),
        ("11", "💰 薪资对标", "按岗位/地区/级别查询市场薪资基准"),
        ("12", "🎤 面试准备", "STAR 故事库 + 公司研究 + 出题 + 模拟面试"),
        ("13", "🚀 Setup 初始化", "引导式导入 CV/证书/LinkedIn/推荐信"),
        ("14", "📋 简历模板", "管理行业级简历模板 (fintech/web3/AI/LaTeX)"),
        ("15", "🔌 渠道管理", "注册/删除/测试岗位搜索渠道"),
        ("16", "🎯 ATS 命中检查", "JD 关键词 vs 简历词频命中表（本地运行，不耗 LLM）"),
        ("17", "🛡️ 事实核对", "核对生成简历的数字/日期/公司名 vs 源简历，防 AI 编造（本地运行）"),
        ("0", "🚪 退出", ""),
    ]
    for num, label, desc in options:
        desc_part = f"  [dim]- {desc}[/dim]" if desc else ""
        console.print(f"  [bold]{num}[/bold]  {label}{desc_part}")
    console.print()


def main():
    show_banner()
    _check_new_interview_docs()

    while True:
        show_menu()
        choice = Prompt.ask("请选择", choices=["1","2","3","4","5","6","7","8","9","10","11","12","13","14","15","16","17","0"], default="1")

        try:
            if choice == "1":
                from agent.generator import run_generate
                run_generate()
            elif choice == "2":
                from agent.optimizer import run_optimize
                run_optimize()
            elif choice == "3":
                from agent.matcher import run_matcher
                result = run_matcher()
                if result:
                    resume_path, jd_text = result
                    from agent.customizer import run_customize
                    run_customize(resume_path=resume_path, jd_text=jd_text)
                    if Confirm.ask("\n顺手生成配套 Cover Letter?", default=True):
                        from agent.cover_letter import run_cover_letter
                        run_cover_letter()
            elif choice == "4":
                from agent.customizer import run_customize
                run_customize()
            elif choice == "5":
                from agent.translator import run_translate
                run_translate()
            elif choice == "6":
                from agent.project_experience import run_project_experience
                run_project_experience()
            elif choice == "7":
                from agent.applicant_tracker import run_applicant_tracker
                run_applicant_tracker()
            elif choice == "8":
                from agent.job_scraper_menu import run_job_scraper_menu
                run_job_scraper_menu()
            elif choice == "9":
                from agent.cover_letter import run_cover_letter
                run_cover_letter()
            elif choice == "10":
                from agent.upskill import run_upskill
                run_upskill()
            elif choice == "11":
                from agent.salary_lookup import run_salary_lookup
                run_salary_lookup()
            elif choice == "12":
                from agent.interview_prep import run_interview_prep
                run_interview_prep()
            elif choice == "13":
                from agent.setup import run_setup
                run_setup()
            elif choice == "14":
                from agent.template_manager import run_template_manager
                run_template_manager()
            elif choice == "15":
                from agent.portal_manager import run_portal_manager
                run_portal_manager()
            elif choice == "16":
                from agent.ats_check import run_ats_check
                run_ats_check()
            elif choice == "17":
                from agent.validator import run_verify
                run_verify()
            elif choice == "0":
                console.print("\n[bold green]再见！祝你求职顺利 🎉[/bold green]\n")
                break
        except KeyboardInterrupt:
            console.print("\n[yellow]已取消[/yellow]")
        except Exception as e:
            console.print(f"\n[red]出错: {e}[/red]")


if __name__ == "__main__":
    main()
