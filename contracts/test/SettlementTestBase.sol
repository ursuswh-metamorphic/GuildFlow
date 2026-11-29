// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {AgreementRegistry} from "../src/AgreementRegistry.sol";
import {EvidenceRegistry} from "../src/EvidenceRegistry.sol";
import {MilestoneEscrow} from "../src/MilestoneEscrow.sol";
import {ProtocolCodec} from "../src/ProtocolCodec.sol";

interface VmSettlement {
    function addr(uint256) external pure returns (address);
    function sign(uint256, bytes32) external pure returns (uint8, bytes32, bytes32);
    function prank(address) external;
    function warp(uint256) external;
    function expectRevert() external;
    function expectRevert(bytes4) external;
}

contract AdversarialAsset is ERC20 {
    uint8 public mode;
    address public feeRecipient;
    address public callback;
    bytes public callbackData;
    bool public reentrySucceeded;

    constructor() ERC20("LOCAL synthetic adversarial asset", "TEST") {
        require(block.chainid == 31337);
    }

    function decimals() public pure override returns (uint8) {
        return 6;
    }

    function mint(address account, uint256 value) external {
        _mint(account, value);
    }

    function attack(uint8 kind, address target, bytes calldata data) external {
        mode = kind;
        callback = target;
        callbackData = data;
    }

    function feeOn(address recipient) external {
        feeRecipient = recipient;
    }

    function transfer(address to, uint256 value) public override returns (bool) {
        if (mode == 1) return false;
        if (mode == 3) (reentrySucceeded,) = callback.call(callbackData);
        return super.transfer(to, value);
    }

    function transferFrom(address from, address to, uint256 value) public override returns (bool) {
        if (mode == 1) return false;
        if (mode == 3) (reentrySucceeded,) = callback.call(callbackData);
        return super.transferFrom(from, to, value);
    }

    function _update(address from, address to, uint256 value) internal override {
        if (
            mode == 2 && from != address(0) && to != address(0)
                && (feeRecipient == address(0) || to == feeRecipient)
        ) {
            super._update(from, to, value - 1);
            super._update(from, address(0), 1);
        } else {
            super._update(from, to, value);
        }
    }
}

abstract contract SettlementTestBase {
    VmSettlement internal constant vm =
        VmSettlement(address(uint160(uint256(keccak256("hevm cheat code")))));
    AgreementRegistry internal registry;
    EvidenceRegistry internal evidence;
    MilestoneEscrow internal escrow;
    AdversarialAsset internal asset;
    address internal client;
    address internal resolver;
    address internal outsider = address(0x7777);
    address internal operator = address(0xBEEF);
    address[] internal members;
    uint256[] internal memberKeys;
    bytes32 internal project;
    bytes32 internal constant M1 = bytes32(uint256(1));
    bytes32 internal constant ROOT = keccak256("synthetic evidence");

    function setUp() public virtual {
        vm.warp(1_800_000_000);
        registry = new AgreementRegistry();
        evidence = new EvidenceRegistry(registry, operator);
        asset = new AdversarialAsset();
        escrow = new MilestoneEscrow(IERC20(address(asset)), registry, evidence);
        client = vm.addr(101);
        resolver = vm.addr(404);
        memberKeys = new uint256[](3);
        memberKeys[0] = 202;
        memberKeys[1] = 303;
        memberKeys[2] = 505;
        for (uint256 i; i < 3; ++i) {
            for (uint256 j = i + 1; j < 3; ++j) {
                if (vm.addr(memberKeys[i]) > vm.addr(memberKeys[j])) {
                    (memberKeys[i], memberKeys[j]) = (memberKeys[j], memberKeys[i]);
                }
            }
        }
        members = new address[](3);
        for (uint256 i; i < 3; ++i) {
            members[i] = vm.addr(memberKeys[i]);
        }
        project = registry.deriveProjectId(client, bytes12(uint96(123)));
    }

    function terms(bytes32 id, uint256 version)
        internal
        view
        returns (ProtocolCodec.Terms memory t)
    {
        uint256[] memory amounts = new uint256[](3);
        amounts[0] = 72_000_000;
        amounts[1] = 63_000_000;
        amounts[2] = 45_000_000;
        uint16[] memory bps = new uint16[](3);
        for (uint256 i; i < 3; ++i) {
            bps[i] = 5000;
        }
        return ProtocolCodec.Terms(
            project,
            version,
            id,
            address(asset),
            180_000_000,
            uint64(block.timestamp + 1000),
            120,
            60,
            180,
            members,
            amounts,
            bps
        );
    }

    function sign(uint256 key, bytes32 digest) internal pure returns (bytes memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, digest);
        return abi.encodePacked(r, s, v);
    }

    function activate(bytes32 root) internal {
        uint256 version = registry.activeVersion(project);
        (bytes32 previous,) = registry.getVersion(project, version);
        AgreementRegistry.Agreement memory a = AgreementRegistry.Agreement(
            project,
            version + 1,
            previous,
            keccak256(abi.encode("synthetic manifest", version + 1)),
            root,
            keccak256(abi.encode(client, members, resolver)),
            block.timestamp + 1 days
        );
        bytes32 digest = registry.agreementDigest(a);
        bytes[] memory s = new bytes[](5);
        s[0] = sign(101, digest);
        for (uint256 i; i < 3; ++i) {
            s[i + 1] = sign(memberKeys[i], digest);
        }
        s[4] = sign(404, digest);
        registry.activate(a, client, members, resolver, s);
    }

    function fund(ProtocolCodec.Terms memory t) internal {
        activate(ProtocolCodec.termsLeaf(t));
        asset.mint(client, t.budget);
        vm.prank(client);
        asset.approve(address(escrow), t.budget);
        vm.prank(client);
        escrow.fund(t, new bytes32[](0));
    }

    function submit(address payee) internal {
        vm.prank(payee);
        evidence.anchor(project, M1, payee, ROOT);
        vm.prank(payee);
        escrow.submit(project, M1, ROOT);
    }

    function tranche(address payee) internal view returns (MilestoneEscrow.Tranche memory) {
        return escrow.getTranche(project, M1, payee);
    }

    function conservation() internal view {
        MilestoneEscrow.Milestone memory m = escrow.getMilestone(project, M1);
        require(m.outstanding + m.paid + m.refunded == m.budget, "MILESTONE_CONSERVATION");
        require(
            escrow.totalOutstanding() + escrow.totalPaid() + escrow.totalRefunded()
                == escrow.totalFunded(),
            "GLOBAL_CONSERVATION"
        );
        require(asset.balanceOf(address(escrow)) >= escrow.totalOutstanding(), "SOLVENCY");
    }
}
