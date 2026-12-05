// Builds the Docker images that the content uses as machines, from the folders in examples/.
// This covers both labs (../content/labs) and the machines embedded in skill-path modules
// (../content/modules), since a module section can also start a machine. The CyberRange only
// starts images that are already on this computer, so run this once after cloning, and again
// after adding a lab or a module machine:
//
//   node build-lab-images.mjs           builds the images that are missing
//   node build-lab-images.mjs --all     builds every one again, after changing a machine
//
// An image club/<name>:latest is built from examples/<name>.

import { execFileSync } from 'node:child_process'
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const content = join(here, '..', 'content')
// images whose folder has another name
const FOLDERS = { 'club/staff-portal:latest': 'web-container' }
const all = process.argv.includes('--all')

const present = (image) => {
  try {
    execFileSync('docker', ['image', 'inspect', image], { stdio: 'ignore' })
    return true
  } catch {
    return false
  }
}

// Every "image:" line in a YAML file names a machine image. A module can list several.
const imagesInFile = (file) => {
  const found = []
  for (const m of readFileSync(file, 'utf8').matchAll(/^\s+image:\s*["']?([^\s"']+)/gm)) found.push(m[1])
  return found
}

// Walk content/ for lab.yml and module.yml and collect every image they reference.
const images = new Set()
const scan = (dir) => {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry)
    if (statSync(full).isDirectory()) scan(full)
    else if (entry === 'lab.yml' || entry === 'module.yml') for (const image of imagesInFile(full)) images.add(image)
  }
}
scan(content)

let built = 0
const missing = []
for (const image of [...images].sort()) {
  const name = image.replace(/^club\//, '').replace(/:.*$/, '')
  const folder = join(here, 'examples', FOLDERS[image] ?? name)
  if (!existsSync(join(folder, 'Dockerfile'))) {
    missing.push(image)
    continue
  }
  if (!all && present(image)) continue
  console.log(`Building ${image} from examples/${FOLDERS[image] ?? name} ...`)
  execFileSync('docker', ['build', '-q', '-t', image, folder], { stdio: 'inherit' })
  built++
}

console.log(`${images.size} machine images, ${built} built now.`)
if (missing.length) console.log(`No folder in examples/ for: ${missing.join(', ')}`)
