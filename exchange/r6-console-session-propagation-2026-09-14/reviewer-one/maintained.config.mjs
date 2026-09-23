import config from './vitest.config.mjs'
export default {...config,test:{...config.test,include:['src/console/SessionPropagation.test.tsx','src/console/SessionPropagationMatrix.test.tsx']}}
