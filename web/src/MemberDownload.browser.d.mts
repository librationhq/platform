export type OpenPage = {
  asked: string[]
  evaluate(expression: string): Promise<unknown>
  until(expression: string): Promise<void>
}
export function builtFiles(): Promise<Map<string, string>>
export function withPage<T>(command: string, files: Map<string, string>, path: string,
  lost: (name: string) => boolean | 'cut' | 'silent', use: (page: OpenPage) => Promise<T>): Promise<T>
