import {readFileSync} from 'node:fs'
import {test,expect} from 'vitest'
import {parseResult} from './snapshot/web/src/console/holdsReview'
import type {HoldsReview} from './snapshot/web/src/console/holdsReview'

const rows=readFileSync(new URL('./actual-action-responses.jsonl',import.meta.url),'utf8')
  .trim().split('\n').map(line=>JSON.parse(line))
const reviews=new Map<string,HoldsReview>()
let resultCount=0
for(const row of rows) {
  if(row.path.endsWith('-review')&&row.status===200) {
    reviews.set(row.path.slice(0,-7),row.body)
  } else if(row.status===200&&row.body.format==='holds-action-result/v1') {
    const review=reviews.get(row.path)
    const ordinal=++resultCount
    test(`actual result ${ordinal}: ${row.body.act}`,()=>{
      expect(review).toBeDefined()
      // The browser already parsed/displayed this actual preparation. This
      // replay qualifies its actual returned-record pair, not a new read view.
      const result=parseResult(row.body,review!)
      expect(result).not.toBeNull()
      expect(result!.record).toEqual(row.body.record)
    })
  }
}
test('the capture includes exactly four real successful acts',()=>{
  expect(resultCount).toBe(4)
  const loss=JSON.parse(readFileSync(new URL('./lost-response.json',import.meta.url),'utf8'))
  expect(loss.actual_status).toBe(200)
  // This body was deliberately replaced with502 before browser receipt.
  expect(loss.actual_response.record.staging_id).toBe('dcd8c89b-727c-47a0-a9d5-20c942ad1ac8')
})
