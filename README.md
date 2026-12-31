# HEYOA skills

Short guides that let an everyday model make good things quickly. Each one sets a budget, does the fiddly work in scripts, and says when to stop.

| Skill | Makes | Built on |
|---|---|---|
| [logo](logo/SKILL.md) | Three logo concepts on one sheet, with vector files | [logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) by kaankiziltug |
| [poster](poster/SKILL.md) | One poster as SVG and PNG | [antialgorithm](https://github.com/mankidev/antialgorithm) by mankidev |
| [page](page/SKILL.md) | A one-page website | [Hallmark](https://github.com/Nutlope/hallmark) by its contributors |
| [last30days](last30days/SKILL.md) | What people said about a topic in the last days, with a table of the sources that could and could not be read | [last30days](https://github.com/mvanhorn/last30days-skill) by mvanhorn, run unchanged at one checked version |

The ideas in these guides come from the skills on the right. Use those when you want the full method: they go deeper and ask for more time.

## Use one

Give your agent this line, with your own request:

> Use the logo skill from https://github.com/heyoa-ai/skills to design a logo for Juniper & Rye, a small sourdough bakery in Portland.

The agent fetches the folder and follows its `SKILL.md`:

```bash
git clone --depth 1 https://github.com/heyoa-ai/skills heyoa-skills
```

The scripts need Python 3, and `page` also needs Node and an internet connection for fonts and photographs. In our tests with an everyday model, fifteen different requests took 2 to 7 minutes each.

## Made with them

![Three logo concepts for a bakery on one sheet](examples/logo.jpg)

![Posters for a bake sale, a jazz night and a moving sale](examples/posters.jpg)

MIT. See [LICENSE](LICENSE).
