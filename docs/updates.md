# Updating this Project

## Results
Due to parkrun's anti-bot measures, running the scripts via GitHub Actions was not viable (requesting websites return 405 and a page requiring human verification). Instead, the script can be run on a local device, and results pushed to the repository. This guide has been written assuming the installation and use of [`uv`](https://docs.astral.sh/uv/).  
```bash
# Windows
./scripts/update-results.bat

# Linux
./scripts/update-results.sh
```

## Webpages
To create a new page for a statistic, the general steps are
1. Create a new page
1. Add a new route to `main.tsx`
1. Add the page to the site layout

In these instructions replace `stat-name`, `StatName`, etc with the actual name of the stat, matching the case of the example.

### Create a New Page
Create a new page in `website/src/pages` named `StatName.tsx`. Below is an example of a basic page.  

```typescript
import StatNameData from '../data/statistics/stat.json';

export default function StatName() {
  return (
    <>
      <div className="page-heading">
        <div>
          <h1>P Index</h1>
          <p>
            stat description
          </p>
        </div>
      </div>
    </>
  );
}
```

### `main.tsx` Route
In `website/src/main.tsx`, import the page with `import StatName from './pages/StatName';` and add the following line to the list of routes `<Route path="/stat-name" element={<StatName/>}>`

### Add the Page to the Site Layout
In `website/src/components/SiteLayout.tsx`, add the following to the `statisticsLinks` list: `{ to: '/stats/stat-name', label: 'Stat Name' },`