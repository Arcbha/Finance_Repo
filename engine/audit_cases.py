#!/usr/bin/env python3
"""engine/audit_cases.py — the 16 cases of Archit's audit of the 22 and 23 December posts and the five of his plan of 24 December, one test or more behind each.

    python3 engine/audit_cases.py            run every case; exit 0 = all covered and passing
    python3 engine/audit_cases.py --list     which tests stand behind which case

A test joins a case by naming it (R01 …) in its own source: docstring, a parameter's comment, or the comment line above it. Tests that
were there before the audit are named in KNOWN. A case with no test is printed as not covered and fails the run: it is never left out of
the list. `rehearse.py --suite regression` runs this first. Free.
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
CASES = {
    "R01": "the same Brent fact on two body slides: the plan is refused",
    "R02": "a chip bullet on the oil slide: the unrelated fact is refused",
    "R03": "fuel costs said to have risen, with no source for it: the claim is refused",
    "R04": "a repair asked to print a number another rule forbids: the conflict is found first",
    "R05": "the previous close called today's close before the open: the wording is refused",
    "R06": "a past post handed the next day's market data: the data is refused",
    "R07": "buyback eligibility beyond the facts: the wording is refused",
    "R08": "AMD turned into Amd: the name keeps its capitals",
    "R09": "too few separate stories: fewer slides",
    "R10": "a cover clip that moves enough but leaves a ghost: no automatic approval",
    "R11": "a repair cancels the freshness check: the check is scheduled again",
    "R12": "no freshness sign-off: the post cannot be published",
    "R13": "the same repair on the same inputs: no second payment",
    "R14": "all slides made but the desk says no: needs repair, not finished",
    "R15": "a repair that breaks another required rule: taken back",
    "R16": "an approved figure changed by a word repair: refused",
    "R17": "a build that dies after an answer or a picture arrived: neither is bought again",
    "R18": "two workers ask for the same picture or build: one request",
    "R19": "corrections that go round in circles: they stop, and what is left is reported",
    "R20": "a financial fact changed after approval: everything made from it is made again",
    "R21": "a cover clip refused twice: a still cover marked needs-repair, never a third clip",
    "R22": "the plan's own headline clashes with an earlier slide's body: the body changes, the words call can",
    "R23": "a cover clip that passed, judged again unchanged: the pass stands",
    "R24": "a short second look leaves a field empty: the first look's words stay",
    "R25": "a new slide makes a finished one wrong: the finished one is written again before the copy check",
    "R26": "words the plan fixed, a subsidiary's own name, a table over its room: code settles them, no request",
    "R27": "a cover headline with a mood and no news: the cover call puts it right, not the dry run",
    "R28": "a finding that names its own remedy: code applies it, no request",
    "R29": "an editor picture under a quarter of the slide's size: enlarged twice before the cover is rendered",
    "R30": "the reviewer's own words one over the room, or a term they do explain: they fit with no request",
    "R31": "a refused blank page: another picture is asked for, not the same one again",
    "R32": "a bought cover clip refused over the words: the free movement comes before the still",
    "R33": "one idea on two slides, and the reviewer's new words drop it from one: that slide is repaired",
    "R34": "a fact its article prints is kept: a measure, a year or a period is no company and no figure",
    "R35": "wording readers had to guess at (an empty row, whose quarter, which group): caught before the review",
    "R36": "a wording helper fails on a slide shape nobody saved: the writer's words stand and the run goes on",
    "R37": "a paid answer in another wrapping, or cut off in one slide: its whole slides are used",
    "R38": "a sentence with no name, or with a seller in it: its figure keeps the right owner, so a true fact is not lost",
    "R39": "a cover headline that ends on its number is one text, so no second cover call is asked for",
    "R40": "a list line that tells the heading again, “paid-up capital” and “dropped as much as 5.34%”: settled without a request",
    "R41": "code that takes a repeated figure out never leaves its verb without one, and a list one word over is said tighter",
    "R42": "a redo of the slide words opens a saved slide whose sentence lost its figure, though every older check passes it",
    "R43": "“declined 7%” is a figure, never a day in December, wherever dates are read",
    "R44": "a plan with one long dek sentence, or a term the post already used on its follow slide: settled without another plan call",
    "R45": "the build machine's set-up hangs before the studio starts: the request is due again at once, not after three hours",
    "R46": "the first slide-words request names the figures the heading prints; a table row with a size and no figure is refused",
    "R47": "a facts answer without numbers is numbered by code, and the paid answer is used",
    "R48": "a parent company keeps its own name (“carved out of Vedanta”), and a table with no figures becomes a line of text",
    "R49": "a last plan with only taste and word-count findings goes on, and a broker's price target never reaches the plan",
    "R50": "a level in words is never turned round, a lender's margin is no share of sales, one cause is asked of one slide",
    "R51": "two long deks and the lens a post was filed with are settled by code, without a second plan call",
    "R52": "a claim a few pixels too wide is set smaller by code, never sent back to the cover call",
    "R53": "a cover prints no body line, and a follow line the page read skips is looked for again at twice the size",
    "R54": "one bad cover line is refused by itself and the other repairs stand; a cover line may use the width its block has",
    "R55": "an empty provider balance is waited for until the top-up, and the finished work is kept",
    "R56": "a right number under the wrong company is refused; who only estimates a figure does not own it",
    "R57": "a price of the trading day is never a close, also with a second date beside it",
    "R58": "a distance from a high is worked out from its two prices (₹349.80 is 35% below ₹538)",
    "R59": "what a deal still needs is kept in the source's words, never invented, and told on a slide",
    "R60": "an estimate, a target or a could is never printed as if it had happened",
    "R61": "a cover that prints one figure twice is put right or stopped before its pictures are bought",
    "R62": "GIFT Nifty's move is never printed from a previous close that is not the last one",
    "R63": "a name inside a longer one is another company: its price never corrects or carries the other's figure",
    "R64": "the gaps inside one slide are not called a drift between slides",
    "R65": "a parent company keeps its own name beside the split, and no figure crosses to the company split off",
    "R66": "a figure keeps its quarter and year from the article to the slide",
    "R67": "a change is told over the period its fact gives, on slides and cover, and the sign-off reads it as the writing stage does",
    "R68": "a true sentence is not held over the article's own date, and the approval a sale waits for stays a fact",
    "R69": "a figure code worked out from two prices is not refused by the plan check",
    "R70": "a kind of business, an unnamed business and a range are read for what they are, so a true plan passes",
    "R71": "code's record-date wording keeps the company and the affected group of the sentence it replaces",
    "R72": "a price on a day the market was shut is put on the session that was meant, or held",
    "R73": "an old failure counts as cleared only when the engine passes it, never because of a stand-in or an outage",
    "R74": "the words step refuses what the dry run would, and a pledge or an unchanged rate is no promise",
    "R75": "a range, a firm's name and a replaced fact keep the meaning the article gives them",
    "R76": "what a reader keeps in mind is no promise of the company",
}
KNOWN = {
    "R08": ["test_fresh_post.py::test_a_house_acronym_goes_back_to_capitals_on_the_slide"],
    "R10": ["test_loop_ghost.py::test_only_a_take_that_comes_back_or_a_flow_is_dissolved"],
    "R14": ["test_reader_accept.py::test_figures_desk_freshness_and_the_rest_still_block"],
    "R15": ["test_repair_round.py::test_a_repair_that_opens_a_gate_is_taken_back"],
    "R16": ["test_repair_round.py::test_an_open_headline_keeps_its_figure"],
    "R17": ["test_failure_paths.py::test_crash_after_opus_answered_asks_opus_once",
            "test_failure_paths.py::test_seedream_crash_before_the_rename_keeps_the_picture",
            "test_failure_paths.py::test_seedance_crash_while_rendering_picks_the_same_task_up"],
    "R18": ["test_seedream.py::SeedreamTest::test_deduplicate_concurrent_workers_and_reject_stale_prompt",
            "test_failure_paths.py::test_same_build_sent_twice_runs_once"],
    "R19": ["test_repair_round.py::test_two_refusals_end_it", "test_repair_round.py::test_a_second_failure_ends_the_run",
            "test_slides_last_round.py::test_a_post_asks_for_its_words_three_times_at_most"],
    "R21": ["test_still_cover.py::test_two_refused_clips_finish_with_the_still"],
    "R22": ["test_early_checks.py::test_a_figure_in_the_closing_headline_goes_back_to_the_earlier_body"],
    "R23": ["test_repair_round.py::test_a_clip_that_passed_is_not_failed_while_it_is_the_same_clip"],
    "R24": ["test_recheck.py::test_a_look_that_says_nothing_of_slide_three_keeps_the_first_looks_sentence"],
    "R25": ["test_slides_last_round.py::test_a_finished_slide_a_new_one_refuses_is_written_again"],
    "R26": ["test_slide_build.py::test_words_a_plan_locks_do_not_stop_a_post",
            "test_slide_build.py::test_a_table_over_its_room_loses_words_by_code_never_a_figure"],
    "R27": ["test_cover_headline.py::test_a_mood_headline_goes_back_to_the_cover_call"],
    "R28": ["test_settle_words.py::test_a_known_term_gets_its_bracket_once", "test_settle_words.py::test_a_figure_in_two_fixed_lines_leaves_the_second"],
    "R29": ["test_upscale_passes.py::test_past_four_times_a_second_pass_reaches_the_size", "test_upscale_passes.py::test_an_older_copy_short_of_the_size_is_made_again"],
    "R30": ["test_slide_build.py::test_a_dek_one_word_over_loses_its_empty_word",
            "test_edition_plan.py::test_a_margin_said_in_plain_words_later_on_the_slide_is_explained"],
    "R31": ["test_repair_round.py::test_a_blank_page_is_not_drawn_again"],
    "R32": ["test_still_cover.py::test_a_wing_moves_for_free_before_the_still"],
    "R33": ["test_repair_round.py::test_a_repeated_idea_belongs_to_the_slide_whose_new_words_drop_it"],
    "R34": ["test_fig_meaning.py::test_a_measure_is_no_company_and_never_another_measure",
            "test_fig_meaning.py::test_a_financial_year_is_neither_a_figure_nor_an_owner"],
    "R35": ["test_settle_words.py::test_a_quarter_gets_the_year_its_fact_gives", "test_settle_words.py::test_what_readers_had_to_decode_goes_back_once"],
    "R36": ["test_settle_words.py::test_a_table_takes_a_term_in_its_dek_and_never_crashes",
            "test_settle_words.py::test_an_error_in_the_polish_never_stops_a_paid_run"],
    "R37": ["test_slide_answers.py::test_every_wrapping_gives_the_same_slides", "test_slide_answers.py::test_a_broken_answer_keeps_what_is_whole_or_says_what_it_was"],
    "R38": ["test_fig_meaning.py::test_a_clause_without_a_name_is_about_the_headlines_subject", "test_fig_meaning.py::test_the_seller_does_not_take_the_price_over",
            "test_fact_index_drop.py::test_a_post_market_fact_with_a_date_and_no_figure_counts"],
    "R39": ["test_cover_ladder.py::test_a_headline_ending_on_its_number_is_one_text"],
    "R40": ["test_settle_words.py::test_a_list_line_that_tells_the_heading_again_is_left_out", "test_slide_answers.py::test_paid_up_capital_is_no_move",
            "test_slide_answers.py::test_a_move_in_points_and_percent_says_what_moved"],
    "R41": ["test_slide_answers.py::test_a_verb_never_loses_its_figure", "test_slide_answers.py::test_a_list_one_word_over_is_said_tighter",
            "test_slide_answers.py::test_inflation_is_a_rate_and_needs_no_of"],
    "R42": ["test_slide_answers.py::test_a_saved_sentence_without_its_figure_is_written_again"],
    "R43": ["test_plan_first_answer.py::test_declined_is_no_month"],
    "R44": ["test_plan_first_answer.py::test_a_dek_sentence_past_its_words_is_settled_by_code",
            "test_plan_first_answer.py::test_a_dek_loses_its_opening_or_its_reason_when_too_long",
            "test_plan_first_answer.py::test_the_follow_slide_does_not_explain_what_the_post_was_about"],
    "R45": ["test_build_setup.py::test_a_failed_set_up_is_tried_again_in_minutes", "test_build_setup.py::test_it_is_not_tried_for_ever",
            "test_build_setup.py::test_a_studio_step_that_failed_is_still_a_failure"],
    "R46": ["test_slide_answers.py::test_the_first_request_names_the_figures_the_heading_prints", "test_slide_answers.py::test_a_row_with_a_size_and_no_figure_is_refused"],
    "R47": ["test_fact_index_drop.py::test_facts_without_ids_are_numbered"],
    "R48": ["test_plan_first_answer.py::test_a_parent_company_keeps_its_own_name", "test_plan_first_answer.py::test_no_table_without_figures"],
    "R49": ["test_plan_first_answer.py::test_a_last_plan_with_only_soft_findings_goes_on", "test_plan_first_answer.py::test_a_price_target_never_reaches_the_plan"],
    "R50": ["test_slide_answers.py::test_a_level_is_never_turned_round", "test_slide_answers.py::test_a_lenders_margin_is_no_share_of_sales",
            "test_slide_answers.py::test_a_cause_is_asked_of_one_slide_and_never_when_the_fact_says_it", "test_slide_answers.py::test_a_small_figure_of_the_cause_may_be_printed",
            "test_slide_answers.py::test_the_posts_own_subject_makes_no_two_lines_the_same"],
    "R51": ["test_plan_first_answer.py::test_the_two_long_deks_of_test_50_are_settled_by_code", "test_edition_plan.py::test_the_lens_the_subject_was_filed_with_is_set_by_code"],
    "R52": ["test_cover_build.py::CoverBuild::test_a_four_line_claim_pushes_the_dek_down", "test_cover_build.py::CoverBuild::test_a_fitted_option_is_kept_when_the_other_fails"],
    "R53": ["test_edition_plan.py::test_the_plan_lands_on_the_carousel_as_the_audit_reads_it", "test_test7_fixes.py::test_a_follow_line_the_whole_page_read_skips_is_still_found"],
    "R54": ["test_repair_round.py::test_a_cover_line_that_cuts_a_company_name_costs_only_itself", "test_repair_round.py::test_a_cover_line_may_use_the_width_its_block_has"],
    "R55": ["test_provider_wait.py::test_an_empty_balance_waits_for_the_top_up"],
    "R56": ["test_claims.py::test_a_right_number_under_the_wrong_company", "test_claims.py::test_who_only_estimates_a_figure_does_not_own_it"],
    "R57": ["test_claims.py::test_a_second_date_does_not_hide_a_price_of_the_day"],
    "R58": ["test_claims.py::test_a_distance_is_worked_out_from_its_two_prices", "test_claims.py::test_the_plans_own_line_is_put_right_by_code", "test_trial_facts.py::test_a_distance_from_the_peak_agrees_with_the_companys_own_close"],
    "R59": ["test_claims.py::test_a_deals_condition_is_kept_in_the_sources_words", "test_claims.py::test_a_slide_says_what_the_deal_still_needs"],
    "R60": ["test_claims.py::test_a_forecast_is_never_told_as_a_fact"],
    "R61": ["test_cover_figure_once.py::test_the_target_is_named_and_its_figure_told_once",
            "test_cover_figure_once.py::test_another_figure_is_left_alone_and_a_repeat_is_named",
            "test_cover_figure_once.py::test_the_dry_run_stops_on_words_no_picture_changes"],
    "R62": ["test_gift_old_close.py::test_the_same_close_over_a_later_close_is_an_old_one",
            "test_gift_old_close.py::test_slide_two_prints_the_level_alone"],
    "R63": ["test_one_company.py::test_another_companys_close_changes_nothing",
            "test_one_company.py::test_the_line_speaks_for_itself_before_its_heading",
            "test_one_company.py::test_more_than_is_true_when_it_is_more",
            "test_one_company.py::test_a_figure_does_not_pass_to_the_company_with_the_shorter_name"],
    "R64": ["test_spacing_one_slide.py::test_one_slide_with_two_gaps_is_no_drift",
            "test_spacing_one_slide.py::test_two_slides_that_differ_still_are"],
    "R65": ["test_parent_name.py::test_the_parent_keeps_its_name", "test_parent_name.py::test_the_short_name_is_still_refused",
            "test_parent_name.py::test_no_figure_crosses_between_the_two"],
    "R66": ["test_quarters.py::test_a_right_quarter_in_any_wording", "test_quarters.py::test_a_wrong_quarter_or_year_is_held",
            "test_quarters.py::test_what_is_not_judged"],
    "R67": ["test_change_period.py::test_a_change_over_the_year_is_not_one_since_the_listing", "test_change_period.py::test_the_same_period_in_other_words_passes",
            "test_change_period.py::test_the_cover_is_put_right_before_a_picture_is_bought", "test_change_period.py::test_the_sign_off_judges_what_the_writing_stage_judges"],
    "R68": ["test_fact_own_day.py::test_the_day_may_stand_anywhere_in_the_sentence", "test_fact_own_day.py::test_a_sale_of_a_subsidiary_keeps_the_approval_it_still_needs",
            "test_fact_own_day.py::test_any_other_day_still_has_to_be_in_the_article", "test_fact_own_day.py::test_the_day_never_makes_an_untrue_sentence_true"],
    "R69": ["test_claims.py::test_a_figure_code_worked_out_passes_the_plan_check"],
    "R70": ["test_claims.py::test_a_kind_of_business_is_no_company", "test_claims.py::test_a_business_the_line_leaves_unnamed_keeps_its_figure",
            "test_claims.py::test_a_range_reads_the_same_in_the_plan_and_in_its_fact"],
    "R71": ["test_event_words.py::test_the_record_date_wording_keeps_its_subject", "test_event_words.py::test_the_record_date_wording_keeps_the_affected_group",
            "test_event_words.py::test_an_oil_companys_own_rise_is_no_guess"],
    "R72": ["test_session_day.py::test_a_close_on_a_holiday_gets_the_session_that_was_meant", "test_session_day.py::test_a_day_the_calendar_cannot_settle_is_held",
            "test_session_day.py::test_the_fact_table_prints_the_right_day", "test_session_day.py::test_a_true_day_and_any_other_date_stay"],
    "R73": ["test_replay_history.py::test_a_build_is_judged_on_its_own_words", "test_replay_history.py::test_a_stand_in_is_never_counted_as_a_repair_or_a_new_fault", "test_replay_history.py::test_a_replay_that_broke_is_no_result"],
    "R74": ["test_words_match_dry_run.py::test_a_group_no_line_names_goes_back_to_the_writer", "test_words_match_dry_run.py::test_an_open_dek_is_held_to_the_dry_runs_rules",
            "test_words_match_dry_run.py::test_the_writer_is_not_asked_to_change_a_locked_dek", "test_assurance.py::test_a_rate_left_alone_and_a_pledge_are_no_promise"],
    "R75": ["test_range_as_written.py::test_a_range_is_read_as_its_fact_stores_it", "test_range_as_written.py::test_another_range_is_still_refused",
            "test_speaker_with_ampersand.py::test_a_named_speaker_is_found_anywhere_in_the_article", "test_fact_own_day.py::test_a_replacement_keeps_the_facts_own_date",
            "test_fact_own_day.py::test_a_close_sentence_may_still_stand_in_without_the_date"],
    "R76": ["test_assurance.py::test_what_a_reader_keeps_in_mind_is_no_promise"],
}


LOG = ENGINE.parent / "design-system/guidelines/error-log.md"
SINCE = 330                   # from here on the error log is the list: an entry is a case, and the tests it names are its cover


def logged(text, engine=ENGINE):
    """{"E-340": (title, [pytest ids])} from the error log. Archit 2026-12-25: "every failure becomes a permanent regression case"; typed in by
    hand, the list was 22 failures behind by the evening. An entry that names no test that is there has none, and test_audit_cases.py fails on it"""
    files = {f.name: f.read_text() for f in engine.glob("test_*.py")}
    out = {}
    for m in re.finditer(r"(?ms)^## (E-(\d+))\b[ ·]*(?:[\d-]{10}[ ·]*)?([^\n]*)\n(.*?)(?=^## |\Z)", text):
        if int(m[2]) < SINCE:
            continue
        names = [n for n in dict.fromkeys(re.findall(r"\btest_\w+(?!\.py)\b(?!\.py)", m[4])) if f"{n}.py" not in files]
        by_name = [f"{f}::{n}" for n in names for f, body in files.items() if re.search(rf"(?m)^def {n}\(", body)]      # one in a class: its file
        whole = [f for f in dict.fromkeys(re.findall(r"\btest_\w+\.py\b", m[4])) if f in files and not any(i.startswith(f + "::") for i in by_name)]
        was = out.get(m[1], (m[3], []))
        out[m[1]] = (was[0], [*dict.fromkeys(was[1] + by_name + whole)])
    return out


def named(text):
    """{case: [test names]} of one test file: a case counts for the function whose own lines name it"""
    lines, got = text.splitlines(), {}

    def walk(body, prefix=""):
        for n in body:
            if isinstance(n, ast.ClassDef):
                walk(n.body, f"{prefix}{n.name}::")
            elif isinstance(n, ast.FunctionDef) and n.name.startswith("test"):
                a = min([n.lineno, *(d.lineno for d in n.decorator_list)]) - 1
                while a and lines[a - 1].lstrip().startswith("#"):
                    a -= 1
                for c in dict.fromkeys(re.findall(r"\bR(?:0[1-9]|1\d|2[0-4])\b", "\n".join(lines[a:n.end_lineno]))):
                    got.setdefault(c, []).append(prefix + n.name)
    walk(ast.parse(text).body)
    return got


def tests(engine=ENGINE):
    """{case: [pytest ids]}; a KNOWN test that was renamed or removed is no cover"""
    out = {c: [] for c in CASES}
    for f in sorted(engine.glob("test_*.py")):
        if f.name == "test_audit_cases.py":
            continue
        for c, names in named(f.read_text()).items():
            out[c] += [f"{f.name}::{n}" for n in names]
    for c, ids in KNOWN.items():
        for i in ids:
            if i not in out[c] and (engine == ENGINE or there(i, engine)):
                out[c].append(i)
    if engine == ENGINE:
        out |= {c: ids for c, (_, ids) in logged(LOG.read_text()).items()}
    return out


def there(i, engine=ENGINE):
    f, _, name = i.partition("::")
    if not name:
        return (engine / f).is_file()
    return (engine / f).is_file() and bool(re.search(rf"def {name.split('::')[-1]}\(", (engine / f).read_text()))


def failed(ids, engine=ENGINE):
    """{pytest id: why} for the tests that did not pass; one pytest run for all of them. A listed test that
    was renamed or removed fails its case: it was left out without a word, and the case passed on less (24 December)"""
    gone = {i: "this test is not in the file any more" for i in ids if not there(i, engine)}
    if gone:
        rest = [i for i in ids if i not in gone]
        return {**gone, **(failed(rest, engine) if rest else {})}
    r = subprocess.run([sys.executable, "-W", "ignore", "-m", "pytest", "-q", "-rfE", "-p", "no:cacheprovider", *ids], cwd=engine,
                       capture_output=True, text=True)
    bad = {}
    for ln in r.stdout.splitlines():
        m = re.match(r"(?:FAILED|ERROR) (?:\S*/)?(test_\w+\.py(?:::[\w:]+)?)\S*(?: - (.*))?", ln)
        if m:
            bad.setdefault(m[1], (m[2] or "error")[:200])
    if r.returncode and not bad:
        bad = dict.fromkeys(ids, (r.stdout + r.stderr).strip()[-200:])
    return bad


def main():
    have = tests()
    cases = CASES | {c: what for c, (what, _) in logged(LOG.read_text()).items() if c in have}
    if "--list" in sys.argv[1:]:
        for c, what in cases.items():
            print(f"{c} · {what}\n    " + ("\n    ".join(have[c]) or "not covered yet"))
        return 0
    bad = failed(sorted({i for ids in have.values() for i in ids}))
    ok = 0
    for c, what in cases.items():
        why = [f"{i}: {bad[k]}" for i in have[c] for k in bad if i == k or i.startswith(k + "::")]
        ok += bool(have[c]) and not why
        print(f"{'✓' if have[c] and not why else '✗'} {c} · {what}" + ("" if have[c] else " · not covered yet") + "".join(f"\n    {w}" for w in why))
    print(f"{'PASS' if ok == len(cases) else 'FAIL'} · {ok} of {len(cases)} audit cases covered and passing · 0 paid")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
