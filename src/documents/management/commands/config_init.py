# RKC: CLI entry point that resets an instance to the default configuration
# shipped with this build (wipe the current configuration, then import the
# bundle) on top of the config_exchange merge engine.
# /end RKC edit
from django.core.management.base import BaseCommand
from django.core.management.base import CommandError

from documents.config_exchange.default_bundle import resolve_default_bundle
from documents.config_exchange.importer import ConfigImporter

CONFIRMATION_WORD = "reset"


class Command(BaseCommand):
    help = (
        "Reset this instance's configuration to the default configuration "
        "shipped with this build: the current tags, document types, "
        "correspondents, storage paths, custom fields, saved views, workflows, "
        "mail accounts/rules and groups are deleted and replaced by the "
        "defaults. Documents, users and their UI settings are not touched."
    )

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "source",
            nargs="?",
            default=None,
            help=(
                "Bundle to reset to, as a directory or a .zip file. Defaults to "
                "the bundle shipped with this build "
                "(documents/config_exchange/defaults/default-config.zip)."
            ),
        )

        parser.add_argument(
            "--passphrase",
            default=None,
            help="Passphrase used to encrypt sensitive fields in the bundle.",
        )

        parser.add_argument(
            "--owner",
            default=None,
            help=(
                "Username that should own the configured objects. When omitted, "
                "owners are matched by username and fall back to no owner "
                "(global)."
            ),
        )

        parser.add_argument(
            "--ui-settings-user",
            dest="ui_settings_user",
            default=None,
            help=(
                "Username to apply the bundle's UI settings to (default: match "
                "by username)."
            ),
        )

        parser.add_argument(
            "--no-preserve-ids",
            dest="preserve_ids",
            default=True,
            action="store_false",
            help=(
                "Let the database assign new primary keys instead of reusing "
                "the ids from the bundle. By default the default ids are reused "
                "so tooling that addresses objects by id (e.g. AI_OCR_TAG_ID) "
                "keeps working."
            ),
        )

        parser.add_argument(
            "--disable-automations",
            dest="disable_automations",
            default=False,
            action="store_true",
            help=(
                "Import workflows and mail rules disabled. By default they keep "
                "the enabled state recorded in the bundle, which is reviewed "
                "along with the code."
            ),
        )

        parser.add_argument(
            "--no-input",
            dest="no_input",
            default=False,
            action="store_true",
            help="Do not ask for confirmation. Required for non-interactive runs.",
        )

        parser.add_argument(
            "--dry-run",
            dest="dry_run",
            default=False,
            action="store_true",
            help=(
                "Validate the bundle and report what would happen, then roll "
                "everything back."
            ),
        )

        parser.add_argument(
            "--no-progress-bar",
            dest="no_progress_bar",
            default=False,
            action="store_true",
            help="If set, the progress bar will not be shown.",
        )

    def handle(self, *args, **options) -> None:
        bundle = resolve_default_bundle(options.get("source")).expanduser().resolve()
        if not bundle.exists():
            raise CommandError(
                f"The default configuration bundle doesn't exist: {bundle}. "
                "Pass --source to reset to another bundle, or create the "
                "default one with config_exporter <target> --zip "
                "--zip-name default-config.",
            )

        self._report_plan(bundle, options)

        if not options["dry_run"] and not options["no_input"]:
            self._confirm()

        importer = ConfigImporter(
            passphrase=options.get("passphrase"),
            owner=options.get("owner"),
            ui_settings_user=options.get("ui_settings_user"),
            dry_run=options["dry_run"],
            # The default bundle is version controlled and reviewed with the
            # code, so its automations keep the state they were exported in.
            keep_enabled=not options["disable_automations"],
            preserve_ids=options["preserve_ids"],
            clear=True,
            no_progress_bar=options["no_progress_bar"],
            stdout=self.stdout,
        )
        importer.run(bundle)

        if options["dry_run"]:
            self.stdout.write("Dry run complete. Nothing was changed.")
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "This instance now runs the default configuration. Users "
                    "were not touched; set mail account credentials and review "
                    "the imported owners.",
                ),
            )

    def _report_plan(self, bundle, options: dict) -> None:
        self.stdout.write(f"Default configuration: {bundle}")
        self.stdout.write(
            self.style.WARNING(
                "Existing configuration (tags, document types, correspondents, "
                "storage paths, custom fields, saved views, workflows, mail "
                "accounts/rules and groups) is deleted and replaced. Tags are "
                "detached from documents and group memberships are not restored.",
            ),
        )
        if options["dry_run"]:
            self.stdout.write("Dry run: no changes will be made.")

    def _confirm(self) -> None:
        self.stdout.write(
            f'Type "{CONFIRMATION_WORD}" to reset the configuration, anything '
            "else aborts:",
        )
        try:
            answer = input()
        except (EOFError, KeyboardInterrupt):
            raise CommandError("Aborted: nothing was changed.")
        if answer.strip().lower() != CONFIRMATION_WORD:
            raise CommandError("Aborted: nothing was changed.")
