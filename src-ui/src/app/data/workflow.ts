import { ObjectWithId } from './object-with-id'
import { WorkflowAction } from './workflow-action'
import { WorkflowTrigger } from './workflow-trigger'

export interface Workflow extends ObjectWithId {
  name: string

  order: number

  enabled: boolean

  triggers: WorkflowTrigger[]

  actions: WorkflowAction[]

  // RKC: lint codes from the API (`can_fire_repeatedly`, `no_outcome_webhook`) (v1.7.8)
  warnings?: string[]
  // /end RKC edit
}
