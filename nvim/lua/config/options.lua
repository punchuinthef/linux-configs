-- Line Numbers
vim.opt.number     = true

-- Highlight Current Line
vim.opt.cursorline = true

-- Highlight Matching Brackets
vim.opt.showmatch  = true

-- Enable Mouse Support
vim.opt.mouse      = "a"

-- Syntax Highlighting
vim.cmd("syntax on")
vim.cmd ("filetype plugin indent on")

-- Completion menu appearance
vim.opt.completeopt = { "menuone", "noinsert", "popup" }

-- Navigate completion suggestions
vim.keymap.set("i", "<C-n>", function()
    if vim.fn.pumvisible() == 1 then
        return "<C-n>"
    end
    return "<C-n>"
end, { expr = true })

vim.keymap.set("i", "<C-p>", function()
    return "<C-p>"
end, { expr = true })
