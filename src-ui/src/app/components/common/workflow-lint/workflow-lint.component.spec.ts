import { ComponentFixture, TestBed } from '@angular/core/testing'

import { WorkflowLintComponent } from './workflow-lint.component'

describe('WorkflowLintComponent', () => {
  let component: WorkflowLintComponent
  let fixture: ComponentFixture<WorkflowLintComponent>

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [WorkflowLintComponent],
    }).compileComponents()

    fixture = TestBed.createComponent(WorkflowLintComponent)
    component = fixture.componentInstance
  })

  it('should render nothing when there are no warnings', () => {
    fixture.detectChanges()

    expect(fixture.nativeElement.querySelector('.workflow-lint')).toBeNull()
  })

  it('should render one entry per known warning', () => {
    component.warnings = ['can_fire_repeatedly', 'no_outcome_webhook']
    fixture.detectChanges()

    const entries = fixture.nativeElement.querySelectorAll('.workflow-lint li')
    expect(entries.length).toBe(2)
    expect(entries[0].textContent).toContain('fire more than once')
    expect(entries[1].textContent).toContain('Mail outcomes')
  })

  it('should ignore codes it does not know', () => {
    component.warnings = ['something_new']
    fixture.detectChanges()

    expect(fixture.nativeElement.querySelector('.workflow-lint')).toBeNull()
  })
})
