import {defineConfig} from 'vitest/config'
export default defineConfig({test:{environment:'jsdom',globals:true,include:[
  'src/console/QuarantineGeneration.test.tsx',
  'src/console/QuarantinePredecessor.test.tsx',
  'src/console/QuarantineReview.test.tsx',
  'src/console/quarantineReview.test.ts',
  'src/console/CaseReadFocus.test.tsx',
  'src/console/ApprovalReview.test.tsx',
  'src/console/ReviewConfirm.test.tsx',
  'src/console/ConsoleReadFailure.test.tsx',
  'src/console/Dispatch.test.tsx',
  'src/console/Quarantine.test.tsx',
  'src/console/Escalations.test.tsx',
  'src/console/CaseReadFailure.test.tsx',
  'src/console/DeliveryFailure.test.tsx',
  'src/console/CaseRoom.test.tsx',
  'src/console/SuppressionCauses.test.tsx',
  'src/console/noticeReview.test.tsx',
  'src/console/NoticeActions.test.tsx',
  'src/console/ConsoleShell.test.tsx',
  'src/console/SessionPropagationMatrix.test.tsx',
  'src/console/SessionRecoveryFocus.test.tsx',
  'src/console/SessionRecoveryCommitGap.test.tsx'
]}})
