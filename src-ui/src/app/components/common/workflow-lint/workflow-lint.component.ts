// RKC: Workflow lint warnings - renders the codes returned by the API in the
// workflow editor, no rule logic here (v1.7.8)
import { Component, Input } from '@angular/core'

/** Codes understood by this component; anything else is ignored. */
const WARNING_CODES = ['can_fire_repeatedly', 'no_outcome_webhook']

@Component({
  selector: 'pngx-workflow-lint',
  templateUrl: './workflow-lint.component.html',
  styleUrls: ['./workflow-lint.component.scss'],
})
export class WorkflowLintComponent {
  @Input()
  warnings: string[] = []

  get shownWarnings(): string[] {
    return (this.warnings ?? []).filter((code) =>
      WARNING_CODES.includes(code)
    )
  }
}
// /end RKC edit
