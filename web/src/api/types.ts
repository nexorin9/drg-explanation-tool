export interface GroupRequest {
  primary_diagnosis: string
  diagnosis_name?: string
  secondary_diagnoses?: string[]
  primary_procedure?: string
  procedure_name?: string
  procedures?: string[]
}

export interface DRGAlternative {
  code: string
  name: string
  weight: number
  avg_cost: number
}

export interface GroupResponse {
  drg_code: string
  drg_name: string
  mdc: string
  weight: number
  avg_cost: number
  confidence: number
  grouping_reason: string
  explanation: string
  alternatives: DRGAlternative[]
}